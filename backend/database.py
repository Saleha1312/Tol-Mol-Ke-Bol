import json
from insforge_client import get_client

async def get_cached_search(query: str):
    client = get_client()
    result = await client.select(
        "search_cache",
        columns="results",
        filters={"query": f"eq.{query}"},
        limit=1,
    )
    if result["error"] or not result["data"]:
        return None
    row = result["data"]
    if isinstance(row, list) and len(row) > 0:
        raw = row[0].get("results")
        if isinstance(raw, str):
            return json.loads(raw)
        return raw
    return None


async def set_cached_search(query: str, results: list):
    client = get_client()
    await client.upsert(
        "search_cache",
        records=[{
            "query": query,
            "results": json.dumps(results),
        }],
    )
