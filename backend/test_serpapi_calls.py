"""A search must stay cheap: SerpAPI bills every call."""

import asyncio
import unittest
from unittest.mock import AsyncMock, patch

import httpx

import main

LINK = "https://www.flipkart.com/item-{}/p/itm{}?pid=X{}"


class SerpApiCallsTest(unittest.TestCase):
    def setUp(self):
        self.calls = []
        self.cache = {}

    def _respond(self, request):
        params = request.url.params
        self.calls.append(params["engine"])
        if params["engine"] == "google_shopping":
            return httpx.Response(200, json={"shopping_results": [
                {"title": f"Item {n}", "source": "Flipkart", "extracted_price": 100 + n, "price": f"₹{100 + n}",
                 # the first two have no lookup token and must not use up the allowance
                 **({"serpapi_immersive_product_api": f"https://serpapi.com/search.json?page_token={n}"} if n > 1 else {})}
                for n in range(20)]})
        n = params["page_token"]
        return httpx.Response(200, json={"product_results": {"stores": [
            {"name": "Flipkart", "link": LINK.format(n, n, n), "price": f"₹{100 + int(n)}", "extracted_price": 100 + int(n)}]}})

    def _search(self, query):
        real, transport = httpx.AsyncClient, httpx.MockTransport(self._respond)

        async def save(key, results):
            self.cache[key] = results

        with patch.object(main, "SERPAPI_KEY", "test"), \
             patch.object(main, "get_cached_search", AsyncMock(side_effect=self.cache.get)), \
             patch.object(main, "set_cached_search", save), \
             patch.object(main.httpx, "AsyncClient", lambda **kw: real(transport=transport)):
            return asyncio.run(main.search_groceries(q=query, category=None, _user={}))

    def test_search_uses_six_calls_and_repeat_uses_none(self):
        results = self._search("Boat  Airdopes")
        self.assertEqual(self.calls.count("google_shopping"), 1)
        self.assertEqual(self.calls.count("google_immersive_product"), 5)
        self.assertEqual(len(results), 5)

        self.assertEqual(self._search(" boat airdopes "), results)
        self.assertEqual(len(self.calls), 6)


if __name__ == "__main__":
    unittest.main()
