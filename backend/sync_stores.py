"""Seed / resync the affiliate_stores table from the store catalog and
flush the search cache.

Run after creating the tables (supabase/schema.sql):
    cd backend && python sync_stores.py
"""

import asyncio

from supabase_client import get_client
from stores_catalog import STORES
from affiliate_config import STORE_AFFILIATE


async def main():
    client = get_client()

    records = []
    for (key, display, category, priority, search_url, _aliases) in STORES:
        cfg = STORE_AFFILIATE.get(key, {})
        provider = cfg.get("provider", "earnkaro")
        link = cfg.get("earnkaro_link") or cfg.get("search_template") or search_url
        if not link:
            continue
        records.append({
            "store_name": display,
            "affiliate_type": "Amazon Associates" if provider == "amazon" else "EarnKaro",
            "affiliate_base_url": link,
            "category": category,
            "priority": priority,
            "status": True,
        })

    print("Deleting existing affiliate_stores rows...")
    res = await client.delete("affiliate_stores", filters={"id": "gte.0"}, return_representation=False)
    if res["error"]:
        raise SystemExit(f"Delete failed: {res['error']}")

    print("Flushing search_cache...")
    res = await client.delete("search_cache", filters={"query": "neq."}, return_representation=False)
    if res["error"]:
        print(f"  warning: {res['error']}")

    print(f"Inserting {len(records)} partner stores...")
    res = await client.upsert("affiliate_stores", records=records, on_conflict="store_name",
                              return_representation=False)
    if res["error"]:
        raise SystemExit(f"Insert failed: {res['error']}")

    check = await client.select("affiliate_stores", columns="store_name")
    count = len(check["data"] or []) if not check["error"] else "?"
    print(f"Done. affiliate_stores now has {count} rows.")


if __name__ == "__main__":
    asyncio.run(main())
