"""Search result cache in Supabase (search_cache table).

The cache is optional: if the database is missing, slow or down, reads
return None and writes are skipped, so search still works (it just calls
SerpAPI every time).
"""

import asyncio
import json
from datetime import datetime, timedelta, timezone

from supabase_client import get_client

CACHE_TIMEOUT = 3.0  # seconds
CACHE_TTL = timedelta(hours=24)  # saves SerpAPI calls; prices can be up to a day old
INCOMPLETE_TTL = timedelta(hours=1)  # some store lookups failed: retry sooner


async def get_cached_search(query: str):
    try:
        client = get_client()
        result = await asyncio.wait_for(
            client.select(
                "search_cache",
                columns="results",
                filters={
                    "query": f"eq.{query}",
                    "cached_at": f"gt.{(datetime.now(timezone.utc) - CACHE_TTL).isoformat()}",
                },
                limit=1,
            ),
            timeout=CACHE_TIMEOUT,
        )
    except Exception as exc:
        print(f"[cache] read skipped: {exc!r}")
        return None
    if result["error"] or not result["data"]:
        return None
    row = result["data"]
    if isinstance(row, list) and len(row) > 0:
        raw = row[0].get("results")
        if isinstance(raw, str):
            return json.loads(raw)
        return raw
    return None


async def set_cached_search(query: str, results: list, ttl: timedelta = CACHE_TTL):
    """Save results for `ttl` (at most CACHE_TTL) by dating the entry back."""
    try:
        client = get_client()
        await asyncio.wait_for(
            client.upsert(
                "search_cache",
                records=[{
                    "query": query,
                    "results": results,
                    "cached_at": (datetime.now(timezone.utc) - (CACHE_TTL - ttl)).isoformat(),
                }],
                on_conflict="query",
                return_representation=False,
            ),
            timeout=CACHE_TIMEOUT,
        )
    except Exception as exc:
        print(f"[cache] write skipped: {exc!r}")
