"""Quick test to check if SerpAPI returns results and store detection works."""
import asyncio
import os
import sys
import httpx
from dotenv import load_dotenv
load_dotenv()

sys.stdout.reconfigure(encoding='utf-8')

SERPAPI_KEY = os.getenv("SERPAPI_API_KEY", "")
print(f"SerpAPI key present: {bool(SERPAPI_KEY)}")

async def test():
    params = {
        "engine": "google_shopping",
        "q": "whey protein",
        "api_key": SERPAPI_KEY,
        "gl": "in",
        "hl": "en",
    }
    async with httpx.AsyncClient(timeout=15.0) as client:
        res = await client.get("https://serpapi.com/search", params=params)
    print(f"SerpAPI status: {res.status_code}")
    if res.status_code == 200:
        data = res.json()
        results = data.get("shopping_results", [])
        print(f"Total shopping results: {len(results)}")

        # Print ALL unique sources
        sources = set()
        for r in results:
            src = r.get("source", "")
            sources.add(src)
        print(f"\nAll unique sources ({len(sources)}):")
        for s in sorted(sources):
            print(f"  - {s}")

        from main import detect_store_key
        from stores_catalog import TARGET_STORES, STORE_DISPLAY_NAMES, STORE_ALIASES
        print(f"\nTarget stores: {len(TARGET_STORES)}")
        detected = 0
        for r in results:
            key = detect_store_key(r.get("title", ""), r.get("source", ""))
            if key:
                detected += 1
                display = STORE_DISPLAY_NAMES.get(key, key)
                print(f"  MATCH: {display} - {r.get('title', '')[:60]}")
        print(f"\nDetected: {detected}/{len(results)}")

        # Also check which sources WOULD match
        print(f"\nAliased sources check:")
        for src in sorted(sources):
            key = detect_store_key("test product", src)
            if key:
                print(f"  '{src}' -> {key}")
    else:
        print(f"Error: {res.text[:500]}")

asyncio.run(test())
