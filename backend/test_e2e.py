"""End-to-end test: search then redirect."""
import sys
sys.stdout.reconfigure(encoding="utf-8")

from fastapi.testclient import TestClient
from main import app

c = TestClient(app, raise_server_exceptions=False)

r = c.get("/search?q=whey+protein")
products = r.json()
print(f"Got {len(products)} products\n")

for p in products[:8]:
    store = p["store"]
    title = p["title"][:40]
    link = p["link"]
    r2 = c.get(
        "/api/affiliate/redirect",
        params={"store": store, "product": p["title"], "url": link},
        follow_redirects=False,
    )
    loc = r2.headers.get("location", "NONE")
    print(f"{store:15s} | {title:40s} | -> {loc[:100]}")
