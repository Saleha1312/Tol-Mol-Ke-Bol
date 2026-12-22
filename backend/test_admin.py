"""Offline checks of the admin write routes.

Run: python test_admin.py  (no DB or network required)
"""

import asyncio

import httpx
from fastapi.testclient import TestClient

import affiliate
from auth import require_admin
from main import app

STORE = {"store_name": "Test Store", "affiliate_base_url": "https://example.com"}
WRITES = [
    ("POST", "/settings", {"amazon_tracking_id": "test-21"}),
    ("POST", "/stores", STORE),
    ("PUT", "/stores/1", STORE),
    ("POST", "/stores/1/toggle?status=false", None),
    ("DELETE", "/stores/1", None),
]


class FakeClient:
    """Stands in for SupabaseClient: records calls and gives a fixed outcome."""

    def __init__(self, outcome):
        self.outcome = outcome
        self.calls = []

    def __getattr__(self, method):
        async def call(table, **kwargs):
            await asyncio.sleep(0)
            self.calls.append((method, table, kwargs))
            if isinstance(self.outcome, Exception):
                raise self.outcome
            return self.outcome
        return call


def send(outcome, method, path, body=None):
    fake = FakeClient(outcome)
    affiliate.get_client = lambda: fake
    resp = TestClient(app).request(method, "/api/affiliate/admin" + path, json=body)
    return resp, fake.calls


def run_tests():
    app.dependency_overrides[require_admin] = lambda: {"id": "test"}

    ok = {"data": [{"id": 1}], "error": None}
    for write in WRITES:
        assert send(ok, *write)[0].status_code == 200, write
    print("Successful writes return 200.")

    failures = [
        ({"data": None, "error": "409: duplicate key"}, 409),
        ({"data": None, "error": "400: bad column"}, 502),
        (httpx.ConnectTimeout("slow"), 503),
    ]
    for outcome, status in failures:
        for write in WRITES:
            resp, _ = send(outcome, *write)
            assert resp.status_code == status, (write, status, resp.status_code)
            assert isinstance(resp.json()["detail"], str)
    print("Failed writes return an error status and a message.")

    for write in WRITES[2:]:
        assert send({"data": [], "error": None}, *write)[0].status_code == 404, write
    print("Changing a store that doesn't exist returns 404.")

    _, calls = send(ok, "POST", "/stores", STORE)
    _, table, kwargs = calls[0]
    assert table == "affiliate_stores" and kwargs["on_conflict"] == "store_name"
    assert "tracking_parameters" not in kwargs["records"][0], "an edit would wipe the stored parameters"
    _, calls = send(ok, "POST", "/stores", {**STORE, "tracking_parameters": {"a": "b"}})
    assert calls[0][2]["records"][0]["tracking_parameters"] == '{"a": "b"}'
    print("Store saves match on store_name and keep unsent tracking parameters.")

    for method, path in (("POST", "/stores"), ("PUT", "/stores/1")):
        _, calls = send(ok, method, path, {**STORE, "store_name": "  Test Store ", "priority": 0})
        saved = calls[0][2]["records"][0] if method == "POST" else calls[0][2]["data"]
        assert saved["store_name"] == "Test Store" and saved["priority"] == 0, saved
        resp, calls = send(ok, method, path, {**STORE, "store_name": "   "})
        assert resp.status_code == 422 and not calls
    print("Store names are trimmed, blank names refused, and priority 0 is kept.")

    print("\nAll admin checks passed.")


if __name__ == "__main__":
    run_tests()
