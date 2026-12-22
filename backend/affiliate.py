"""Affiliate redirect handler.

Modular, config-driven approach:
    - Amazon → exact product page + Associates tag
    - Other stores → exact product page as an EarnKaro profit link
      (converter API), else a Cuelinks deep link, else the plain product
      page (untracked, logged as direct_product_untracked)
    - No product page → Amazon search + tag, or the store's static
      EarnKaro profit link

To add a new store: just add an entry in affiliate_config.py. That's it.
"""

import asyncio
import json
import re
from urllib.parse import quote, urlparse, parse_qs, urlencode, urlunparse
from typing import Annotated, Any, Awaitable, Dict, Optional, Set
from fastapi import APIRouter, Depends, Request, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, Field, StringConstraints
import httpx

from auth import require_admin
from supabase_client import get_client
from stores_catalog import STORE_DISPLAY_NAMES, STORE_CATEGORIES
from affiliate_config import STORE_AFFILIATE, get_affiliate_link, get_provider
from earnkaro import amazon_product_link, earnkaro_product_link, clean_product_url
from cuelinks import cuelinks_product_link

router = APIRouter()

# The database must never hold up a shopper's redirect.
DB_STATUS_TIMEOUT = 2.0   # seconds to wait for the store on/off check
DB_LOG_TIMEOUT = 10.0     # click logging runs in the background
_background_tasks: Set[asyncio.Task] = set()


async def _log_click(client, record: Dict[str, Any]) -> None:
    try:
        await asyncio.wait_for(
            client.insert("click_tracking", records=[record], return_representation=False),
            timeout=DB_LOG_TIMEOUT,
        )
    except Exception as exc:
        print(f"[affiliate] click log skipped: {exc!r}")


# ── Helpers ───────────────────────────────────────────────────────────

def resolve_store_key(store: str) -> Optional[str]:
    """Resolve a store name or key to its canonical key."""
    store_norm = store.strip().lower()
    for key, display in STORE_DISPLAY_NAMES.items():
        if store_norm == display.lower() or store_norm == key:
            return key
    for key, display in STORE_DISPLAY_NAMES.items():
        if store_norm in display.lower() or display.lower() in store_norm:
            return key
    return None


def clean_product_title(title: str) -> str:
    """Strip noise words from product title for cleaner search queries."""
    cleaned = re.sub(
        r"\b(?:Pack\s*of\s*\d+|Combo|Set\s*of\s*\d+|Best\s*Seller|Top\s*Rated|"
        r"Trending|Popular|Limited\s*Edition|Exclusive|Special\s*Offer|Deal\s*of|"
        r"Inclusive\s*of\s*all\s*taxes|inc\.\s*tax|incl\.\s*tax|"
        r"MRP\s*:?\s*₹?[\d,.]+|\d+%\s*off)\s*",
        "", title, flags=re.IGNORECASE
    )
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if len(cleaned) > 80:
        cleaned = cleaned[:80].rsplit(" ", 1)[0]
    return cleaned


def store_domain(store_key: str) -> Optional[str]:
    """The store's real domain (e.g. flipkart.com), taken from its search URL."""
    template = STORE_AFFILIATE.get(store_key, {}).get("search_template") or ""
    host = (urlparse(template.replace("{q}", "x")).hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    return host or None


def belongs_to_store(url: str, store_key: str) -> bool:
    """True only if url is http(s) on the store's own domain or a subdomain of it.

    Stops look-alike hosts such as flipkart.evil.com or notflipkart.com.
    """
    domain = store_domain(store_key)
    if not domain:
        return False
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    return parsed.scheme in ("http", "https") and (host == domain or host.endswith("." + domain))


# ── Redirect Route ─────────────────────────────────────────────────────

@router.get("/redirect")
async def affiliate_redirect(
    request: Request,
    store: str,
    product: str,
    url: Optional[str] = None,
    search_query: Optional[str] = None,
):
    """Redirect to store with affiliate tracking.

    Flow:
        1. Amazon → exact product page + your Associates tag
        2. Other stores → exact product page as your EarnKaro profit link
           (converter API), else as a Cuelinks deep link
        Fallbacks: Amazon search + tag; store's static EarnKaro link.
    """
    store_key = resolve_store_key(store)
    if not store_key:
        raise HTTPException(status_code=404, detail="Unknown store.")

    # Check if store has affiliate config
    config = STORE_AFFILIATE.get(store_key)
    if not config:
        raise HTTPException(status_code=404, detail=f"No affiliate config for {store}.")

    # Check store status in DB. The database is optional here: if it can't
    # be reached (missing Supabase keys, outage), skip the check and the
    # click log below, but still send the shopper to the store.
    try:
        client = get_client()
    except Exception as exc:
        print(f"[affiliate] database unavailable, redirecting without it: {exc}")
        client = None
    store_status: Dict[str, Any] = {}
    try:
        if client is None:
            raise RuntimeError("no database client")
        status_result = await asyncio.wait_for(
            client.select("affiliate_stores", columns="store_name,status"),
            timeout=DB_STATUS_TIMEOUT,
        )
        if not status_result["error"] and status_result["data"]:
            for s in status_result["data"]:
                store_status[s["store_name"].lower()] = s["status"]
    except Exception:
        pass

    store_name = STORE_DISPLAY_NAMES.get(store_key, store)
    if store_status.get(store_name.lower()) is False:
        raise HTTPException(status_code=404, detail="Store is currently disabled.")

    # ── Build redirect URL ───────────────────────────────────────────
    # Goal: always land on the exact product page, with your affiliate
    # tracking on it.
    #   Amazon  -> product URL + your Associates tag
    #   Others  -> EarnKaro profit link, else Cuelinks, else plain page
    from main import is_direct_product_url, unwrap_direct_url  # lazy: avoid circular import

    product_url = unwrap_direct_url((url or "").strip())
    # Only follow URLs that really belong to this store (no open redirect).
    has_product_page = (
        bool(product_url)
        and belongs_to_store(product_url, store_key)
        and is_direct_product_url(product_url, store_key)
    )
    # Render's proxy appends the real client IP as the last X-Forwarded-For entry.
    forwarded = request.headers.get("x-forwarded-for", "")
    client_ip = (forwarded.split(",")[-1].strip() if forwarded
                 else (request.client.host if request.client else "unknown"))

    redirect_url = None
    strategy = None

    if config["provider"] == "amazon":
        if has_product_page:
            redirect_url = amazon_product_link(product_url)
            strategy = "amazon_product_tag"
        else:
            search_url = f"https://www.amazon.in/s?k={quote(clean_product_title(product))}"
            redirect_url = amazon_product_link(search_url)
            strategy = "amazon_search_tag"
    else:
        if has_product_page:
            # 1. EarnKaro profit link (needs EARNKARO_API_TOKEN)
            # 2. Cuelinks deep link  (needs CUELINKS_CID)
            redirect_url = await earnkaro_product_link(product_url, client_id=client_ip)
            if redirect_url:
                strategy = "earnkaro_product_link"
            elif (cl := cuelinks_product_link(clean_product_url(product_url), subid=store_key)):
                redirect_url = cl
                strategy = "cuelinks_product_link"
            else:
                # No converter available: still open the exact item page,
                # minus other affiliates' tracking params.
                redirect_url = clean_product_url(product_url)
                strategy = "direct_product_untracked"
        else:
            # No product page known: use the store's ready-made profit link
            # so the click is still tracked.
            redirect_url = config.get("earnkaro_link")
            strategy = "earnkaro_store_link"
            if not redirect_url:
                search_template = config.get("search_template")
                if search_template and "{q}" in search_template:
                    redirect_url = search_template.format(q=quote(clean_product_title(product)))
                    strategy = "store_search_untracked"
                else:
                    raise HTTPException(
                        status_code=404,
                        detail=f"No affiliate link configured for {store_name}.",
                    )

    # ── Log click (background, never delays the redirect) ─────────────
    if client is not None:
        record = {
            "product": product[:250],
            "store": store_name,
            "category": STORE_CATEGORIES.get(store_key, "Marketplaces"),
            "device": request.headers.get("user-agent", "Unknown")[:250],
            "referral_source": request.headers.get("referer", "Unknown")[:250],
            "affiliate_network": config.get("provider", "unknown"),
            "click_value": 12.00,
            "redirect_strategy": strategy,
            "search_query": clean_product_title(product)[:200],
        }
        task = asyncio.create_task(_log_click(client, record))
        _background_tasks.add(task)
        task.add_done_callback(_background_tasks.discard)

    return RedirectResponse(url=redirect_url, status_code=302)


# ── Admin Endpoints ────────────────────────────────────────────────────

# Every route on this router requires an admin; add new admin routes here.
admin_router = APIRouter(prefix="/admin", dependencies=[Depends(require_admin)])

class SettingsUpdate(BaseModel):
    amazon_tracking_id: Optional[str] = None
    earnkaro_affiliate_id: Optional[str] = None

class StoreCreateUpdate(BaseModel):
    store_name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    affiliate_type: str = "EarnKaro"
    affiliate_base_url: str
    category: str = "Marketplaces"
    status: bool = True
    priority: int = 80
    tracking_parameters: Optional[Dict[str, Any]] = Field(default_factory=dict)

async def _write(request: Awaitable[Dict[str, Any]], must_match: bool = False) -> None:
    """Await a database write and raise an HTTP error if it did not happen.

    The client returns database errors instead of raising them. With
    `must_match`, a write that changed no rows (unknown id) is a 404.
    """
    try:
        result = await request
    except httpx.HTTPError as exc:
        print(f"[admin] database unreachable: {exc!r}")
        raise HTTPException(status_code=503, detail="The database can't be reached right now. Try again in a minute.")
    error = result["error"]
    if error:
        print(f"[admin] write failed: {error}")
        if error.startswith("409"):
            raise HTTPException(status_code=409, detail="Another store already has this name.")
        raise HTTPException(status_code=502, detail="The database rejected the change, so nothing was saved.")
    if must_match and not result["data"]:
        raise HTTPException(status_code=404, detail="This store no longer exists. Reload the page.")


def _store_record(payload: StoreCreateUpdate) -> Dict[str, Any]:
    record = payload.model_dump(exclude={"tracking_parameters"})
    # The dashboard form doesn't send these: leave the stored ones alone.
    if "tracking_parameters" in payload.model_fields_set:
        record["tracking_parameters"] = json.dumps(payload.tracking_parameters or {})
    return record


@admin_router.get("/settings")
async def get_settings():
    client = get_client()
    result = await client.select("affiliate_settings", columns="key,value")
    if result["error"]:
        return {}
    return {s["key"]: s["value"] for s in result["data"]}

@admin_router.post("/settings")
async def update_settings(payload: SettingsUpdate):
    client = get_client()
    records = []
    if payload.amazon_tracking_id is not None:
        records.append({"key": "amazon_tracking_id", "value": payload.amazon_tracking_id})
    if payload.earnkaro_affiliate_id is not None:
        records.append({"key": "earnkaro_affiliate_id", "value": payload.earnkaro_affiliate_id})
    if records:
        await _write(client.upsert("affiliate_settings", records=records))
    return {"status": "success"}

@admin_router.get("/stores")
async def get_stores():
    client = get_client()
    result = await client.select(
        "affiliate_stores",
        columns="*",
        order="category.asc,priority.desc,store_name.asc",
    )
    if result["error"]:
        return []
    stores = result["data"] or []
    for s in stores:
        raw = s.get("tracking_parameters", "{}")
        if isinstance(raw, str):
            try:
                s["tracking_parameters"] = json.loads(raw)
            except Exception:
                s["tracking_parameters"] = {}
    return stores

@admin_router.post("/stores")
async def create_or_update_store(payload: StoreCreateUpdate):
    client = get_client()
    await _write(client.upsert(
        "affiliate_stores",
        records=[_store_record(payload)],
        on_conflict="store_name",
    ))
    return {"status": "success", "store_name": payload.store_name}

@admin_router.put("/stores/{store_id}")
async def update_store(store_id: int, payload: StoreCreateUpdate):
    client = get_client()
    await _write(client.update(
        "affiliate_stores",
        data=_store_record(payload),
        filters={"id": f"eq.{store_id}"},
    ), must_match=True)
    return {"status": "success"}

@admin_router.post("/stores/{store_id}/toggle")
async def toggle_store(store_id: int, status: bool):
    client = get_client()
    await _write(client.update(
        "affiliate_stores",
        data={"status": status},
        filters={"id": f"eq.{store_id}"},
    ), must_match=True)
    return {"status": "success"}

@admin_router.delete("/stores/{store_id}")
async def delete_store(store_id: int):
    client = get_client()
    await _write(client.delete(
        "affiliate_stores",
        filters={"id": f"eq.{store_id}"},
    ), must_match=True)
    return {"status": "success"}

@admin_router.get("/reports")
async def get_reports():
    client = get_client()
    result = await client.rpc("get_reports")
    if result["error"]:
        return {"error": result["error"]}
    return result["data"]


# Must come after all admin routes are defined.
router.include_router(admin_router)
