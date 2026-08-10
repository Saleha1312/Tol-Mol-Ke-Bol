"""Affiliate redirect handler.

Modular, config-driven approach:
    - Amazon → search URL + Associates tag (product name searched)
    - All other stores → product page link from SerpAPI (direct)

To add a new store: just add an entry in affiliate_config.py. That's it.
"""

import json
import re
from urllib.parse import quote, urlparse, parse_qs, urlencode, urlunparse
from typing import Optional, Dict, Any
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, Field
import httpx

from insforge_client import get_client
from stores_catalog import STORE_DISPLAY_NAMES, STORE_CATEGORIES
from affiliate_config import STORE_AFFILIATE, get_affiliate_link, get_provider

router = APIRouter()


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
        1. Amazon → amazon.in/s?k={product_name}&tag=saleha1312-21
        2. Other stores → product page link from SerpAPI (direct)

    The product name from the card is always used for Amazon search.
    For other stores, the actual product page URL is used.
    """
    store_key = resolve_store_key(store)
    if not store_key:
        raise HTTPException(status_code=404, detail="Unknown store.")

    # Check if store has affiliate config
    config = STORE_AFFILIATE.get(store_key)
    if not config:
        raise HTTPException(status_code=404, detail=f"No affiliate config for {store}.")

    # Check store status in DB
    client = get_client()
    store_status: Dict[str, Any] = {}
    try:
        status_result = await client.select(
            "affiliate_stores",
            columns="store_name,status",
        )
        if not status_result["error"] and status_result["data"]:
            for s in status_result["data"]:
                store_status[s["store_name"].lower()] = s["status"]
    except Exception:
        pass

    store_name = STORE_DISPLAY_NAMES.get(store_key, store)
    if store_status.get(store_name.lower()) is False:
        raise HTTPException(status_code=404, detail="Store is currently disabled.")

    # ── Build redirect URL from config ───────────────────────────────
    redirect_url = None
    strategy = None

    if config["provider"] == "amazon":
        # Amazon: append tag to direct URL or search URL
        tag = config.get("search_template", "").split("tag=")[-1] if "tag=" in config.get("search_template", "") else "saleha1312-21"
        if url and "amazon.in" in url:
            sep = "&" if "?" in url else "?"
            redirect_url = f"{url}{sep}tag={tag}"
            strategy = "amazon_direct_url_tag"
        else:
            product_query = clean_product_title(product)
            search_url = f"https://www.amazon.in/s?k={quote(product_query)}"
            sep = "&" if "?" in search_url else "?"
            redirect_url = f"{search_url}{sep}tag={tag}"
            strategy = "amazon_search_tag"
    else:
        # All other stores:
        # 1. Direct product page URL if available
        # 2. Store specific search URL for product title
        # 3. EarnKaro profit link fallback
        if url and url.strip():
            redirect_url = url.strip()
            strategy = "direct_product_url"
        else:
            search_template = config.get("search_template")
            if search_template and "{q}" in search_template:
                product_query = clean_product_title(product)
                redirect_url = search_template.format(q=quote(product_query))
                strategy = "store_search_fallback"
            else:
                earnkaro_link = config.get("earnkaro_link")
                if earnkaro_link:
                    redirect_url = earnkaro_link
                    strategy = "earnkaro_affiliate_redirect"
                else:
                    raise HTTPException(
                        status_code=404,
                        detail=f"No affiliate link configured for {store_name}.",
                    )

    # ── Log click ────────────────────────────────────────────────────
    category = STORE_CATEGORIES.get(store_key, "Marketplaces")
    try:
        user_agent = request.headers.get("user-agent", "Unknown")
        referer = request.headers.get("referer", "Unknown")

        await client.insert(
            "click_tracking",
            records=[{
                "product": product[:250],
                "store": store_name,
                "category": category,
                "device": user_agent[:250],
                "referral_source": referer[:250],
                "affiliate_network": config.get("provider", "unknown"),
                "click_value": 12.00,
                "redirect_strategy": strategy,
                "search_query": clean_product_title(product)[:200],
            }],
            return_representation=False,
        )
    except Exception:
        pass

    return RedirectResponse(url=redirect_url, status_code=302)


# ── Admin Endpoints ────────────────────────────────────────────────────

class SettingsUpdate(BaseModel):
    amazon_tracking_id: Optional[str] = None
    earnkaro_affiliate_id: Optional[str] = None

class StoreCreateUpdate(BaseModel):
    store_name: str
    affiliate_type: str = "EarnKaro"
    affiliate_base_url: str
    category: str = "Marketplaces"
    status: bool = True
    priority: int = 80
    tracking_parameters: Optional[Dict[str, Any]] = Field(default_factory=dict)

@router.get("/admin/settings")
async def get_settings():
    client = get_client()
    result = await client.select("affiliate_settings", columns="key,value")
    if result["error"]:
        return {}
    return {s["key"]: s["value"] for s in result["data"]}

@router.post("/admin/settings")
async def update_settings(payload: SettingsUpdate):
    client = get_client()
    records = []
    if payload.amazon_tracking_id is not None:
        records.append({"key": "amazon_tracking_id", "value": payload.amazon_tracking_id})
    if payload.earnkaro_affiliate_id is not None:
        records.append({"key": "earnkaro_affiliate_id", "value": payload.earnkaro_affiliate_id})
    if records:
        await client.upsert("affiliate_settings", records=records)
    return {"status": "success"}

@router.get("/admin/stores")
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

@router.post("/admin/stores")
async def create_or_update_store(payload: StoreCreateUpdate):
    client = get_client()
    await client.upsert(
        "affiliate_stores",
        records=[{
            "store_name": payload.store_name,
            "affiliate_type": payload.affiliate_type,
            "affiliate_base_url": payload.affiliate_base_url,
            "category": payload.category,
            "status": payload.status,
            "priority": payload.priority,
            "tracking_parameters": json.dumps(payload.tracking_parameters or {}),
        }],
    )
    return {"status": "success", "store_name": payload.store_name}

@router.put("/admin/stores/{store_id}")
async def update_store(store_id: int, payload: StoreCreateUpdate):
    client = get_client()
    await client.update(
        "affiliate_stores",
        data={
            "store_name": payload.store_name,
            "affiliate_type": payload.affiliate_type,
            "affiliate_base_url": payload.affiliate_base_url,
            "category": payload.category,
            "status": payload.status,
            "priority": payload.priority,
            "tracking_parameters": json.dumps(payload.tracking_parameters or {}),
        },
        filters={"id": f"eq.{store_id}"},
    )
    return {"status": "success"}

@router.post("/admin/stores/{store_id}/toggle")
async def toggle_store(store_id: int, status: bool):
    client = get_client()
    await client.update(
        "affiliate_stores",
        data={"status": status},
        filters={"id": f"eq.{store_id}"},
    )
    return {"status": "success"}

@router.delete("/admin/stores/{store_id}")
async def delete_store(store_id: int):
    client = get_client()
    await client.delete(
        "affiliate_stores",
        filters={"id": f"eq.{store_id}"},
    )
    return {"status": "success"}

@router.get("/admin/reports")
async def get_reports():
    client = get_client()
    result = await client.rpc("get_reports")
    if result["error"]:
        return {"error": result["error"]}
    return result["data"]
