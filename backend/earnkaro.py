"""Affiliate link builders for exact product pages.

Amazon  -> product URL with your Amazon Associates tag (?tag=...).
Others  -> product URL converted into an EarnKaro profit link through the
           EarnKaro link-converter API, using your account's API token.

Environment variables (backend/.env):
    AMAZON_ASSOCIATE_TAG   your Associates tracking ID, e.g. saleha1312-21
    EARNKARO_API_TOKEN     token from your EarnKaro account (Profile -> API)
    EARNKARO_API_URL       optional override of the converter endpoint
"""

import os
import re
import time
from typing import Dict, Optional, Tuple
from urllib.parse import urlparse, parse_qsl, urlencode, urlunparse

import httpx  # pyrefly: ignore [missing-import]
from dotenv import load_dotenv  # pyrefly: ignore [missing-import]

load_dotenv()

AMAZON_ASSOCIATE_TAG = os.getenv("AMAZON_ASSOCIATE_TAG", "saleha1312-21")
EARNKARO_API_TOKEN = os.getenv("EARNKARO_API_TOKEN", "")
EARNKARO_API_URL = os.getenv(
    "EARNKARO_API_URL", "https://ekaro-api.affiliaters.in/api/converter/public"
)

# Converted links rarely change, so keep them for a day to save API calls
# and make repeat clicks instant.
_CACHE_TTL_SECONDS = 24 * 60 * 60
_CACHE_MAX = 5000
_cache: Dict[str, Tuple[float, str]] = {}

_URL_RE = re.compile(r"https?://\S+")

# Other people's affiliate/tracking params that must not override ours.
_STRIP_PARAMS = {
    "tag", "ascsubtag", "linkcode", "linkid", "ref_", "ref",
    "affid", "affextparam1", "affextparam2", "utm_source", "utm_medium",
    "utm_campaign", "utm_content", "utm_term", "gclid", "srsltid",
}


def _clean_query(url: str) -> Tuple:
    parsed = urlparse(url)
    params = [
        (k, v) for k, v in parse_qsl(parsed.query, keep_blank_values=True)
        if k.lower() not in _STRIP_PARAMS
    ]
    return parsed, params


def amazon_product_link(url: str, tag: str = AMAZON_ASSOCIATE_TAG) -> str:
    """Return the Amazon product URL with exactly one tag= set to our tag."""
    parsed, params = _clean_query(url)
    params.append(("tag", tag))
    return urlunparse(parsed._replace(query=urlencode(params)))


def clean_product_url(url: str) -> str:
    """Drop third-party tracking params before sending a URL to EarnKaro."""
    parsed, params = _clean_query(url)
    return urlunparse(parsed._replace(query=urlencode(params)))


async def earnkaro_product_link(url: str) -> Optional[str]:
    """Convert a store product URL into your EarnKaro profit link.

    Returns None when no token is set or the API call fails, so the caller
    can fall back.
    """
    if not EARNKARO_API_TOKEN:
        return None

    product_url = clean_product_url(url)
    now = time.time()
    hit = _cache.get(product_url)
    if hit and now - hit[0] < _CACHE_TTL_SECONDS:
        return hit[1]

    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.post(
                EARNKARO_API_URL,
                headers={
                    "Authorization": f"Bearer {EARNKARO_API_TOKEN}",
                    "Content-Type": "application/json",
                },
                json={"deal": product_url, "convert_option": "convert_only"},
            )
        if resp.status_code != 200:
            print(f"[earnkaro] HTTP {resp.status_code}: {resp.text[:200]}")
            return None
        body = resp.json()
    except Exception as exc:  # network error / bad JSON
        print(f"[earnkaro] convert failed: {exc}")
        return None

    if not body.get("success"):
        print(f"[earnkaro] API refused: {str(body)[:200]}")
        return None

    # The API returns the converted text; pull the first URL out of it.
    data = body.get("data")
    text = data if isinstance(data, str) else str(data or "")
    match = _URL_RE.search(text)
    if not match:
        return None
    converted = match.group(0).rstrip(").,")

    # Unsupported links come back unchanged — treat that as a failure.
    if converted == product_url or converted == url:
        return None

    if len(_cache) >= _CACHE_MAX:
        _cache.clear()
    _cache[product_url] = (now, converted)
    return converted
