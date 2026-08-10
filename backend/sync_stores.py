"""One-off DB sync: replace affiliate_stores with the EarnKaro catalog and
flush the search cache. Mirrors migrations/20260719000000_earnkaro-profit-links.sql
for environments without the insforge CLI.

Run: python sync_stores.py
"""

import asyncio

from insforge_client import get_client
from stores_catalog import STORES


async def main():
    client = get_client()

    print("Deleting existing affiliate_stores rows...")
    res = await client.delete("affiliate_stores", filters={"id": "gte.0"}, return_representation=False)
    if res["error"]:
        print(f"  warning: {res['error']}")

    print("Flushing search_cache...")
    res = await client.delete("search_cache", filters={"query": "neq."}, return_representation=False)
    if res["error"]:
        print(f"  warning: {res['error']}")

    records = [
        {
            "store_name": display,
            "affiliate_type": "EarnKaro",
            "affiliate_base_url": link,
            "category": category,
            "priority": priority,
            "status": True,
        }
        for (_key, display, category, priority, link, _search, _aliases) in STORES
    ]

    print(f"Inserting {len(records)} partner stores...")
    res = await client.upsert("affiliate_stores", records=records)
    if res["error"]:
        raise SystemExit(f"Insert failed: {res['error']}")

    check = await client.select("affiliate_stores", columns="store_name", head=False)
    count = len(check["data"] or []) if not check["error"] else "?"
    print(f"Done. affiliate_stores now has {count} rows.")


if __name__ == "__main__":
    asyncio.run(main())
