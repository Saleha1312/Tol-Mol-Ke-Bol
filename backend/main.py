import os
import re
import asyncio
import weakref
from urllib.parse import quote, urlparse, unquote, parse_qs
from typing import List, Optional, Dict, Any

import httpx  # pyrefly: ignore [missing-import]
from fastapi import Depends, FastAPI, HTTPException, Query  # pyrefly: ignore [missing-import]
from fastapi.middleware.cors import CORSMiddleware  # pyrefly: ignore [missing-import]
from pydantic import BaseModel  # pyrefly: ignore [missing-import]
from dotenv import load_dotenv  # pyrefly: ignore [missing-import]

from database import INCOMPLETE_TTL, get_cached_search, set_cached_search
from auth import require_user

load_dotenv()

app = FastAPI(title="Tol Mol Ke Bol - Product Price Comparison API")

# ── CORS ────────────────────────────────────────────────
# In production, FRONTEND_URL should be set to the Vercel domain.
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")

if ENVIRONMENT == "production":
    origins = [FRONTEND_URL]
else:
    origins = [
        FRONTEND_URL,
        "http://localhost:5173",
        "http://localhost:5500",
        "http://localhost:5501",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5500",
        "http://127.0.0.1:5501",
        "http://127.0.0.1:3000",
    ]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Auth is handled by Supabase Auth in the frontend ─────────
from affiliate import router as affiliate_router, belongs_to_store
app.include_router(affiliate_router, prefix="/api/affiliate", tags=["Affiliate"])

# ── Config & Forbidden Blocklists ─────────────────────────────────
SERPAPI_KEY = os.getenv("SERPAPI_API_KEY", "")

# Mandate: TOL MOL KE BOL compares physical consumer products only.
# Ban all integrations, displays, and searches for financial, travel, digital, or service merchants.
FORBIDDEN_KEYWORDS = {
    "bank", "banking", "credit card", "debit card", "forex card", "rupay", "diners club",
    "loan", "personal loan", "home loan", "car loan", "emi", "mortgage", "overdraft", "payday",
    "finance", "tax filing", "itr", "insurance", "term plan", "lic", "health insurance", "motor insurance",
    "hotel", "resort", "oyo", "booking.com", "agoda", "airbnb", "flight", "air ticket", "airline",
    "indigo", "air india", "spicejet", "vistara", "cleartrip", "goibibo", "easemytrip", "travel package",
    "holiday package", "cab rental", "uber", "ola", "astrology", "horoscope", "kundli", "astrotalk",
    "recharge", "prepaid plan", "postpaid bill", "dth recharge", "education", "course", "degree",
    "byjus", "unacademy", "udemy", "coursera", "upgrad", "coaching", "saas", "software subscription",
    "erp", "crm", "hosting", "web hosting", "server hosting", "cloud server", "hostinger", "bluehost",
    "domain registration", "domain name", "godaddy", "namecheap", "digital service", "seo service",
    "web development", "graphic design", "investment platform", "p2p lending", "chit fund",
    "stock trading", "demat account", "zerodha", "groww", "upstox", "angelone", "mutual fund", "sip"
}

FORBIDDEN_DOMAINS = {
    "policybazaar.com", "makemytrip.com", "hdfcbank.com", "icicibank.com", "sbi.co.in",
    "zerodha.com", "groww.in", "upstox.com", "godaddy.com", "hostinger.in", "astrotalk.com",
    "byjus.com", "unacademy.com", "clear.in", "easemytrip.com", "goibibo.com", "cleartrip.com"
}

# Authorized merchants = ONLY stores with a pre-generated EarnKaro affiliate
# link. The catalog is the single source of truth (backend/stores_catalog.py).
from stores_catalog import (
    TARGET_STORES,
    STORE_CATEGORIES,
    STORE_DISPLAY_NAMES,
    STORE_URLS,
    STORE_ALIASES,
)

# Noise words to strip from product titles for cleaner store search queries
NOISE_PATTERN = re.compile(
    r"\b("
    r"(?:Pack\s*of\s*\d+|Combo|Set\s*of\s*\d+|Assorted|Variant|Random)"
    r"|(?:Free\s*(?:Delivery|Shipping|Sample))"
    r"|(?:Best\s*Seller|Top\s*Rated|Trending|Popular|Recommended)"
    r"|(?:Limited\s*Edition|Exclusive|Special\s*Offer|Deal\s*of)"
    r"|(?:Inclusive\s*of\s*all\s*taxes|inc\.\s*tax|incl\.\s*tax)"
    r"|(?:MRP\s*:?\s*₹?[\d,.]+)"
    r")\s*",
    re.IGNORECASE,
)


def clean_product_title(title: str) -> str:
    """Strip noise from product titles to get a clean search query."""
    cleaned = NOISE_PATTERN.sub("", title)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if len(cleaned) > 60:
        cleaned = cleaned[:60].rsplit(" ", 1)[0]
    return cleaned


def build_store_link(store_key: str, title: str, original_link: str) -> str:
    """Build a direct search URL for the store, using a cleaned product title."""
    url_template = STORE_URLS.get(store_key, "")
    if url_template and "{q}" in url_template:
        query = clean_product_title(title)
        return url_template.format(q=quote(query))
    elif url_template:
        return url_template
    return original_link or ""


def unwrap_direct_url(url: str) -> str:
    """Unwrap direct store product URLs from Google redirect or tracking parameters."""
    if not url:
        return ""
    if "://" not in url:
        return url
    parsed = urlparse(url)
    hostname = (parsed.hostname or "").lower()
    
    # If it's a google redirect or search link
    if "google." in hostname:
        qs = parse_qs(parsed.query)
        for param in ["url", "q", "adurl", "target_url", "url_"]:
            val = qs.get(param, [])
            if val:
                target = val[0]
                if target.startswith("http://") or target.startswith("https://"):
                    return target
    return url


def detect_store_key(title: str, source: str) -> Optional[str]:
    """Detect which authorized store a product belongs to."""
    normalized_source = re.sub(r"[^a-z0-9]", "", source.lower())
    if not normalized_source:
        return None
    for store_key in TARGET_STORES:
        for alias in STORE_ALIASES[store_key]:
            if len(alias) <= 3:
                if normalized_source == alias:
                    return store_key
            elif alias in normalized_source:
                return store_key
    return None


def detect_store_from_hostname(hostname_or_url: str) -> Optional[str]:
    """Detect which authorized store a URL or hostname belongs to."""
    if not hostname_or_url:
        return None
    url = unwrap_direct_url(hostname_or_url)
    if "://" in url:
        parsed = urlparse(url)
        hostname = (parsed.hostname or "").lower()
    else:
        hostname = hostname_or_url.lower()
    
    if not hostname or any(fd in hostname for fd in FORBIDDEN_DOMAINS):
        return None
    host_parts = set(hostname.split("."))
    normalized_host = re.sub(r"[^a-z0-9]", "", hostname)
    for store_key in TARGET_STORES:
        for alias in STORE_ALIASES[store_key]:
            if len(alias) <= 3:
                if alias in host_parts:
                    return store_key
            elif alias in normalized_host:
                return store_key
    return None


def is_forbidden_query(query: str) -> bool:
    """Check if query relates to forbidden categories (financial, travel, saas, digital, hosting, education, etc.)."""
    q_lower = query.lower().strip()
    for kw in FORBIDDEN_KEYWORDS:
        if re.search(rf"\b{re.escape(kw)}[a-z]*\b", q_lower) or kw in q_lower:
            return True
    return False


def is_direct_product_url(url: str, store_key: str) -> bool:
    """Check if URL is a direct product page (not a search results page)."""
    if not url:
        return False
    unwrapped = unwrap_direct_url(url)
    parsed = urlparse(unwrapped)
    hostname = (parsed.hostname or "").lower()
    path = parsed.path.lower()
    
    detected = detect_store_from_hostname(hostname)
    if not detected or detected != store_key:
        return False

    search_patterns = ["/search", "/s?", "catalogsearch", "/listing", "/category"]
    for pattern in search_patterns:
        if pattern in path:
            return False
    
    if path in ("", "/", "/search"):
        return False

    # Amazon search lives at /s?k=... (the query isn't part of path).
    if path == "/s" or path.startswith("/s/"):
        return False
    
    return True


def get_default_image(store_key: str) -> str:
    """Get a default product image placeholder when thumbnail is unavailable."""
    return "https://images.unsplash.com/photo-1526170375885-4d8ecf77b99f?w=400&h=400&fit=crop"


# Bump when result filtering changes, so older cached results are ignored.
CACHE_VERSION = "v2"


def is_trustworthy_offer(offer: dict, price: float, main_price: Any) -> bool:
    """Drop store offers whose price is not what the buyer will pay today.

    Google keeps listing sellers that are out of stock (often with a stale
    price), and some show a monthly EMI amount instead of the full price.
    """
    if price <= 0:
        return False
    details = " ".join(str(v) for v in (offer.get("details_and_offers") or [])).lower()
    if "out of stock" in details or "currently unavailable" in details:
        return False
    # "No cost EMI available" in the details is fine; a price that *is* the
    # monthly instalment (e.g. "₹125/mo") is not.
    price_text = str(offer.get("price", "")).lower()
    if re.search(r"/\s*mo\b|month|\bemi\b", price_text):
        return False
    # A price far below the product's own listed price is a stale or wrong listing.
    if isinstance(main_price, (int, float)) and main_price > 0 and price < 0.4 * main_price:
        return False
    return True


# Each product looked up costs one SerpAPI call, on top of the search itself.
MAX_PRODUCT_LOOKUPS = 5


def search_cache_key(query: str) -> str:
    """Same key for "Boat  Airdopes" and "boat airdopes", to save SerpAPI calls."""
    return f"{CACHE_VERSION}:{' '.join(query.lower().split())}"


async def resolve_immersive_store_data(
    client: httpx.AsyncClient,
    items: List[dict],
) -> Dict[int, Dict[str, Any]]:
    """Fetch google_immersive_product tokens in parallel to extract direct store URLs, live prices, and images.

    A lookup that failed is returned as None.
    """
    try:
        tasks = []
        item_indices = []

        for i, item in enumerate(items):
            if len(tasks) >= MAX_PRODUCT_LOOKUPS:
                break
            token_url = item.get("serpapi_immersive_product_api")
            if token_url:
                parsed = urlparse(token_url)
                qs = parse_qs(parsed.query)
                token = qs.get("page_token", [""])[0]
                if token and SERPAPI_KEY:
                    tasks.append(
                        client.get(
                            "https://serpapi.com/search.json",
                            params={
                                "engine": "google_immersive_product",
                                "page_token": token,
                                "api_key": SERPAPI_KEY,
                            },
                            timeout=8.0,
                        )
                    )
                    item_indices.append(i)

        if not tasks:
            return {}

        responses = await asyncio.gather(*tasks, return_exceptions=True)
        resolved = {}

        for idx, resp in zip(item_indices, responses):
            resolved[idx] = None  # stays None if this lookup failed
            if isinstance(resp, Exception) or getattr(resp, "status_code", 0) != 200:
                continue
            try:
                pr = resp.json().get("product_results", {})
                resolved[idx] = {
                    "stores": pr.get("stores", []),
                    "thumbnails": pr.get("thumbnails", []),
                }
            except Exception:
                continue

        return resolved
    except Exception:
        return {}


class Product(BaseModel):
    title: str
    price: float
    price_display: str
    store: str
    category: str
    image: str
    link: str
    affiliate_link: Optional[str] = None


# ── Routes ──────────────────────────────────────────────
@app.get("/")
def health_check():
    return {"status": "ok", "service": "Tol Mol Ke Bol API", "mandate": "Physical consumer products only"}


# One lock per search being looked up, so identical searches made at the same
# moment share one set of SerpAPI calls. Unused locks are dropped automatically.
_search_locks: "weakref.WeakValueDictionary[str, asyncio.Lock]" = weakref.WeakValueDictionary()


async def find_products(q: str) -> List[dict]:
    """Offers for a query, from the cache if possible, else from SerpAPI."""
    key = search_cache_key(q)
    lock = _search_locks.get(key)
    if lock is None:
        lock = asyncio.Lock()
        _search_locks[key] = lock
    async with lock:
        cached_results = await get_cached_search(key)
        if cached_results is not None:
            return cached_results

        params = {
            "engine": "google_shopping",
            "q": q,
            "api_key": SERPAPI_KEY,
            "gl": "in",
            "hl": "en",
        }
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                res = await client.get("https://serpapi.com/search", params=params)
                if res.status_code != 200:
                    return []
                data = res.json()
                shopping_results = data.get("shopping_results", [])

                try:
                    immersive_data = await resolve_immersive_store_data(client, shopping_results)
                except Exception:
                    immersive_data = {}
        except Exception:
            return []

        seen = set()
        results = []

        for i, item in enumerate(shopping_results):
            title = item.get("title", "")
            source = item.get("source", "")
            imm_info = immersive_data.get(i)

            # Collect potential store offers for this item
            offers_to_process = []

            main_price = item.get("extracted_price")

            # 1. Main seller on SerpAPI item
            main_key = detect_store_key(title, source)
            if main_key:
                price_val = item.get("extracted_price")
                if price_val is None:
                    price_str = item.get("price", "")
                    price_clean = re.sub(r"[^\d.]", "", price_str)
                    try:
                        price_val = float(price_clean) if price_clean else 0.0
                    except ValueError:
                        price_val = 0.0
                original_link = unwrap_direct_url(item.get("link") or item.get("product_link", ""))
                main_offer_info = {
                    "price": item.get("price", ""),
                    "details_and_offers": [
                        *(item.get("extensions") or []),
                        str(item.get("delivery") or ""),
                    ],
                }
                if not is_trustworthy_offer(main_offer_info, float(price_val or 0), None):
                    main_key = None
                    main_price = None  # not a safe yardstick for other stores
            if main_key:
                offers_to_process.append({
                    "store_key": main_key,
                    "source": source,
                    "price": float(price_val),
                    "link": original_link,
                })

            # 2. Additional store offers from immersive product details
            if imm_info and imm_info.get("stores"):
                for s in imm_info["stores"]:
                    s_name = s.get("name", "")
                    s_key = detect_store_key(title, s_name)
                    if s_key:
                        s_link = unwrap_direct_url(s.get("link", ""))
                        s_price = s.get("extracted_price")
                        try:
                            s_price_val = float(s_price) if s_price else 0.0
                        except (ValueError, TypeError):
                            s_price_val = 0.0
                        if not is_trustworthy_offer(s, s_price_val, main_price):
                            continue

                        offers_to_process.append({
                            "store_key": s_key,
                            "source": s_name,
                            "price": s_price_val,
                            "link": s_link,
                        })

            # Image resolution for this item
            image_url = ""
            if imm_info and imm_info.get("thumbnails"):
                first_img = imm_info["thumbnails"][0]
                if isinstance(first_img, str) and first_img:
                    image_url = first_img
                elif isinstance(first_img, dict) and first_img.get("link"):
                    image_url = first_img["link"]

            if not image_url:
                image_url = item.get("thumbnail", "") or item.get("serpapi_thumbnail", "") or ""

            # Process all collected target store offers
            for offer in offers_to_process:
                sk = offer["store_key"]
                pv = offer["price"]
                if pv <= 0:
                    continue

                store_display = STORE_DISPLAY_NAMES.get(sk, offer["source"])
                cat_display = STORE_CATEGORIES.get(sk, "Marketplaces")

                dedup_key = f"{title.lower()}_{store_display}"
                if dedup_key in seen:
                    continue

                # Only list offers that point at this product's own page on
                # the store, so Buy Now always opens the exact item. (Never
                # borrow another product's link from the same store.)
                off_link = offer["link"]
                if not (off_link and is_direct_product_url(off_link, sk)):
                    continue
                product_link = off_link
                seen.add(dedup_key)

                price_display = f"₹{pv:,.2f}".rstrip('0').rstrip('.') if pv == int(pv) else f"₹{pv:,.2f}"
                img_final = image_url or get_default_image(sk)

                results.append({
                    "title": title,
                    "price": float(pv),
                    "price_display": price_display,
                    "store": store_display,
                    "category": cat_display,
                    "image": img_final,
                    "link": product_link,
                })

        if None not in immersive_data.values():
            # Includes "nothing found", so the same search isn't billed again.
            await set_cached_search(key, results)
        elif results:
            # Some lookups failed: keep what we have, but retry soon.
            await set_cached_search(key, results, ttl=INCOMPLETE_TTL)
        return results


@app.get("/search", response_model=List[Product])
async def search_groceries(
    q: str = Query(..., min_length=1, max_length=200, description="Query for physical consumer products"),
    category: Optional[str] = Query(None, description="Optional category filter"),
    _user: dict = Depends(require_user),
):
    q = q.strip()
    
    # 1. Enforce strict mandate banning financial, travel, digital, and service queries
    if is_forbidden_query(q):
        raise HTTPException(
            status_code=400,
            detail="Tol Mol Ke Bol strictly compares physical consumer products. Banking, credit cards, loans, travel, insurance, hosting, and digital services are not supported."
        )

    if not SERPAPI_KEY:
        results = []
    else:
        results = await find_products(q)

    # Filter by category if requested (`All` -> no filter)
    if category and isinstance(category, str) and category.lower() != "all":
        results = [r for r in results if r["category"].lower() == category.lower()]

    results = sorted(results, key=lambda x: x["price"])
    return results



# ── Price verification (scrape actual store pages) ──────

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-IN,en;q=0.9",
    "Accept-Encoding": "gzip, deflate",
}

# Regex patterns to extract prices from store HTML pages
PRICE_PATTERNS = {
    "amazon": [
        re.compile(r'"price"\s*:\s*"?([\d,]+\.?\d*)"?'),
        re.compile(r'class="a-price-whole"[^>]*>([\d,]+)'),
        re.compile(r'id="priceblock_ourprice"[^>]*>.*?(\d[\d,]*\.?\d*)', re.DOTALL),
        re.compile(r'"priceAmount"\s*:\s*([\d,.]+)'),
        re.compile(r'class="a-price"[^>]*>.*?(\d[\d,]+\.?\d*)', re.DOTALL),
        re.compile(r'data-asin-price="([\d,.]+)"'),
    ],
    "flipkart": [
        re.compile(r'"price"\s*:\s*"?([\d,]+\.?\d*)"?'),
        re.compile(r'class="_30jeq3"[^>]*>.*?(\d[\d,]*\.?\d*)', re.DOTALL),
        re.compile(r'class="_16FRkO"[^>]*>.*?(\d[\d,]*\.?\d*)', re.DOTALL),
        re.compile(r'"sellingPrice"\s*:\s*([\d,.]+)'),
        re.compile(r'"finalPrice"\s*:\s*([\d,.]+)'),
    ],
    "myntra": [
        re.compile(r'"price"\s*:\s*"?([\d,]+\.?\d*)"?'),
        re.compile(r'class="product-discountedPrice"[^>]*>.*?(\d[\d,]*)', re.DOTALL),
        re.compile(r'class="product-price"[^>]*>.*?(\d[\d,]*)', re.DOTALL),
        re.compile(r'"discountedPrice"\s*:\s*([\d,.]+)'),
    ],
    "ajio": [
        re.compile(r'"price"\s*:\s*"?([\d,]+\.?\d*)"?'),
        re.compile(r'class="price-original"[^>]*>.*?(\d[\d,]*)', re.DOTALL),
        re.compile(r'class="price-sale"[^>]*>.*?(\d[\d,]*)', re.DOTALL),
        re.compile(r'"offerPrice"\s*:\s*([\d,.]+)'),
    ],
    "croma": [
        re.compile(r'"price"\s*:\s*"?([\d,]+\.?\d*)"?'),
        re.compile(r'class="price"[^>]*>.*?(\d[\d,]*\.?\d*)', re.DOTALL),
        re.compile(r'"sellingPrice"\s*:\s*([\d,.]+)'),
    ],
    "bigbasket": [
        re.compile(r'"price"\s*:\s*"?([\d,]+\.?\d*)"?'),
        re.compile(r'"selling_price"\s*:\s*"?([\d,]+\.?\d*)"?'),
        re.compile(r'class="[^"]*price[^"]*"[^>]*>.*?(\d[\d,]*\.?\d*)', re.DOTALL | re.IGNORECASE),
    ],
    "blinkit": [
        re.compile(r'"price"\s*:\s*"?([\d,]+\.?\d*)"?'),
        re.compile(r'"finalPrice"\s*:\s*"?([\d,]+\.?\d*)"?'),
        re.compile(r'"mrp"\s*:\s*"?([\d,]+\.?\d*)"?'),
    ],
    "instamart": [
        re.compile(r'"price"\s*:\s*"?([\d,]+\.?\d*)"?'),
        re.compile(r'"mrp"\s*:\s*"?([\d,]+\.?\d*)"?'),
    ],
    "swiggy": [
        re.compile(r'"price"\s*:\s*"?([\d,]+\.?\d*)"?'),
        re.compile(r'"mrp"\s*:\s*"?([\d,]+\.?\d*)"?'),
    ],
    "healthkart": [
        re.compile(r'"price"\s*:\s*"?([\d,]+\.?\d*)"?'),
        re.compile(r'class="product-price"[^>]*>.*?(\d[\d,]*\.?\d*)', re.DOTALL),
        re.compile(r'"sellingPrice"\s*:\s*([\d,.]+)'),
    ],
    "decathlon": [
        re.compile(r'"price"\s*:\s*"?([\d,]+\.?\d*)"?'),
        re.compile(r'class="price"[^>]*>.*?(\d[\d,]*\.?\d*)', re.DOTALL),
        re.compile(r'"salesPrice"\s*:\s*([\d,.]+)'),
    ],
    "meesho": [
        re.compile(r'"price"\s*:\s*"?([\d,]+\.?\d*)"?'),
        re.compile(r'class="sc-eDPEul"[^>]*>.*?(\d[\d,]*)', re.DOTALL),
        re.compile(r'"discountedPrice"\s*:\s*([\d,.]+)'),
    ],
    "tatacliq": [
        re.compile(r'"price"\s*:\s*"?([\d,]+\.?\d*)"?'),
        re.compile(r'class="final-price"[^>]*>.*?(\d[\d,]*\.?\d*)', re.DOTALL),
        re.compile(r'"offerPrice"\s*:\s*([\d,.]+)'),
    ],
}


def extract_store_from_url(url: str) -> Optional[str]:
    """Detect which store a URL belongs to."""
    return detect_store_from_hostname(urlparse(url).hostname or "")


def extract_price_from_html(html: str, store: str) -> Optional[float]:
    """Extract price from store HTML using store-specific regex patterns."""
    patterns = PRICE_PATTERNS.get(store, [])
    for pattern in patterns:
        match = pattern.search(html)
        if match:
            price_str = match.group(1).replace(",", "")
            try:
                price = float(price_str)
                if 1 < price < 100000:
                    return price
            except ValueError:
                continue
    return None


async def fetch_store_price(client: httpx.AsyncClient, url: str) -> Optional[float]:
    """Fetch a store page and extract the price."""
    store = extract_store_from_url(url)
    if not store:
        return None
    try:
        # Follow redirects ourselves so every hop stays on the store's own
        # domain; never let a caller-supplied link reach other hosts.
        for _ in range(4):
            if not belongs_to_store(url, store) or urlparse(url).scheme != "https":
                return None
            res = await client.get(url, headers=HEADERS, follow_redirects=False, timeout=10.0)
            if res.is_redirect and res.headers.get("location"):
                url = str(res.url.join(res.headers["location"]))
                continue
            if res.status_code == 200:
                return extract_price_from_html(res.text, store)
            return None
    except Exception:
        pass
    return None


class VerifyRequest(BaseModel):
    products: List[dict]


class VerifiedProduct(BaseModel):
    index: int
    price: float
    price_display: str
    verified: bool


@app.post("/verify-prices", response_model=List[VerifiedProduct])
async def verify_prices(req: VerifyRequest, _user: dict = Depends(require_user)):
    """Fetch actual store pages in parallel and extract real prices."""
    async with httpx.AsyncClient(timeout=12.0) as client:
        tasks = []
        indices = []
        for i, product in enumerate(req.products):
            link = product.get("link", "")
            store_key = extract_store_from_url(link)
            if link and store_key and is_direct_product_url(link, store_key):
                tasks.append(fetch_store_price(client, link))
                indices.append(i)

        results = await asyncio.gather(*tasks, return_exceptions=True)

    verified = []
    for i, price in zip(indices, results):
        if isinstance(price, Exception) or price is None:
            continue
        verified.append(
            VerifiedProduct(
                index=i,
                price=price,
                price_display=f"₹{price:.2f}",
                verified=True,
            )
        )
    return verified
