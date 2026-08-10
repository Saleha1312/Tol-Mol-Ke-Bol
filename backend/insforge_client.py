import os
import json
from typing import Any, Dict, List, Optional

import httpx  # pyrefly: ignore [missing-import]
from dotenv import load_dotenv  # pyrefly: ignore [missing-import]

load_dotenv()

INSFORGE_URL = os.getenv("INSFORGE_URL", "https://4igve8qx.us-east.insforge.app")
INSFORGE_API_KEY = os.getenv("INSFORGE_API_KEY", "")

_client: Optional["InsForgeClient"] = None


class InsForgeClient:
    """Python client for the InsForge PostgREST-compatible REST API."""

    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url.rstrip("/")
        self.headers = {
            "apikey": api_key,
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }

    async def _request(
        self,
        method: str,
        path: str,
        params: Optional[Dict[str, str]] = None,
        json_body: Any = None,
        extra_headers: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        headers = {**self.headers, **(extra_headers or {})}
        url = f"{self.base_url}{path}"
        async with httpx.AsyncClient(timeout=15.0) as http:
            resp = await http.request(
                method, url, headers=headers, params=params, json=json_body
            )
        if resp.status_code >= 400:
            return {"data": None, "error": f"{resp.status_code}: {resp.text[:500]}"}
        body = resp.json() if resp.text else None
        return {"data": body, "error": None, "response_headers": dict(resp.headers)}

    # ── SELECT ──────────────────────────────────────────────────────────

    async def select(
        self,
        table: str,
        columns: str = "*",
        filters: Optional[Dict[str, str]] = None,
        order: Optional[str] = None,
        limit: Optional[int] = None,
        range_from: Optional[int] = None,
        range_to: Optional[int] = None,
        head: bool = False,
    ) -> Dict[str, Any]:
        params: Dict[str, str] = {}
        if columns and columns != "*":
            params["select"] = columns
        if filters:
            params.update(filters)
        if order:
            params["order"] = order
        if limit is not None:
            params["limit"] = str(limit)
        extra: Dict[str, str] = {}
        if range_from is not None and range_to is not None:
            extra["Range-Unit"] = "items"
            extra["Range"] = f"{range_from}-{range_to}"
        if head:
            extra["Prefer"] = "count=exact"
            params["limit"] = "0"
        result = await self._request("GET", f"/api/database/records/{table}", params=params, extra_headers=extra or None)
        if result["error"]:
            return result
        data = result["data"]
        if head:
            resp_headers = result.get("response_headers", {})
            count_header = resp_headers.get("content-range", "")
            return {"data": 0, "error": None, "count": count_header}
        return {"data": data, "error": None}

    # ── INSERT ──────────────────────────────────────────────────────────

    async def insert(
        self,
        table: str,
        records: List[Dict[str, Any]],
        return_representation: bool = True,
    ) -> Dict[str, Any]:
        extra = {}
        if return_representation:
            extra["Prefer"] = "return=representation"
        return await self._request(
            "POST", f"/api/database/records/{table}", json_body=records, extra_headers=extra or None
        )

    # ── UPSERT (INSERT ... ON CONFLICT DO UPDATE) ───────────────────────

    async def upsert(
        self,
        table: str,
        records: List[Dict[str, Any]],
        on_conflict: Optional[str] = None,
        return_representation: bool = True,
    ) -> Dict[str, Any]:
        extra = {"Prefer": "return=representation,resolution=merge-duplicates"}
        return await self._request(
            "POST", f"/api/database/records/{table}", json_body=records, extra_headers=extra
        )

    # ── UPDATE ──────────────────────────────────────────────────────────

    async def update(
        self,
        table: str,
        data: Dict[str, Any],
        filters: Dict[str, str],
        return_representation: bool = True,
    ) -> Dict[str, Any]:
        extra = {}
        if return_representation:
            extra["Prefer"] = "return=representation"
        params = {**filters}
        return await self._request(
            "PATCH", f"/api/database/records/{table}", params=params, json_body=data, extra_headers=extra or None
        )

    # ── DELETE ──────────────────────────────────────────────────────────

    async def delete(
        self,
        table: str,
        filters: Dict[str, str],
        return_representation: bool = True,
    ) -> Dict[str, Any]:
        extra = {}
        if return_representation:
            extra["Prefer"] = "return=representation"
        params = {**filters}
        return await self._request(
            "DELETE", f"/api/database/records/{table}", params=params, extra_headers=extra or None
        )

    # ── RPC (Stored Procedures / Functions) ─────────────────────────────

    async def rpc(
        self,
        function_name: str,
        params: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        return await self._request(
            "POST", f"/api/database/rpc/{function_name}", json_body=params or {}
        )


def get_client() -> InsForgeClient:
    global _client
    if _client is None:
        if not INSFORGE_API_KEY:
            raise RuntimeError("INSFORGE_API_KEY environment variable is not set")
        _client = InsForgeClient(INSFORGE_URL, INSFORGE_API_KEY)
    return _client
