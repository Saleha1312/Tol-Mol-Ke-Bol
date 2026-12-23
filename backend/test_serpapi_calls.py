"""A search must stay cheap: SerpAPI bills every call."""

import asyncio
import unittest
from unittest.mock import AsyncMock, patch

import httpx

import main
from database import CACHE_TTL, INCOMPLETE_TTL

LINK = "https://www.flipkart.com/item-{}/p/itm{}?pid=X{}"


class SerpApiCallsTest(unittest.TestCase):
    def setUp(self):
        self.calls = []
        self.cache = {}
        self.ttls = {}
        self.failing = set()
        self.store = "Flipkart"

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
        if n in self.failing:
            return httpx.Response(500)
        return httpx.Response(200, json={"product_results": {"stores": [
            {"name": self.store, "link": LINK.format(n, n, n), "price": f"₹{100 + int(n)}", "extracted_price": 100 + int(n)}]}})

    def _search(self, *queries):
        real, transport = httpx.AsyncClient, httpx.MockTransport(self._respond)

        async def save(key, results, ttl=CACHE_TTL):
            self.cache[key], self.ttls[key] = results, ttl

        async def run():
            return await asyncio.gather(
                *(main.search_groceries(q=q, category=None, _user={}) for q in queries))

        with patch.object(main, "SERPAPI_KEY", "test"), \
             patch.object(main, "get_cached_search", AsyncMock(side_effect=self.cache.get)), \
             patch.object(main, "set_cached_search", save), \
             patch.object(main.httpx, "AsyncClient", lambda **kw: real(transport=transport)):
            return asyncio.run(run())[0]

    def test_search_uses_six_calls_and_repeat_uses_none(self):
        results = self._search("Boat  Airdopes")
        self.assertEqual(self.calls.count("google_shopping"), 1)
        self.assertEqual(self.calls.count("google_immersive_product"), 5)
        self.assertEqual(len(results), 5)

        self.assertEqual(self._search(" boat airdopes "), results)
        self.assertEqual(len(self.calls), 6)
        self.assertEqual(self.ttls["v2:boat airdopes"], CACHE_TTL)

    def test_same_search_at_the_same_time_is_paid_for_once(self):
        self._search("shoes", "Shoes", "shoes ")
        self.assertEqual(len(self.calls), 6)

    def test_incomplete_results_are_kept_for_an_hour_only(self):
        self.failing = {"3"}
        self.assertEqual(len(self._search("shoes")), 4)
        self.assertEqual(self.ttls["v2:shoes"], INCOMPLETE_TTL)

    def test_failed_search_with_no_results_is_not_saved(self):
        self.failing = {str(n) for n in range(20)}
        self.assertEqual(self._search("shoes"), [])
        self.assertEqual(self.cache, {})

    def test_search_with_no_partner_store_is_not_paid_for_twice(self):
        self.store = "Unknown Shop"
        self.assertEqual(self._search("shoes"), [])
        self._search("shoes")
        self.assertEqual(len(self.calls), 6)


if __name__ == "__main__":
    unittest.main()
