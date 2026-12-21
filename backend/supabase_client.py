"""Minimal async client for Supabase's REST API (PostgREST).

The backend authenticates with the service_role / secret key, which bypasses
Row Level Security. Never expose this key to the frontend.

Environment (backend/.env and Render):
    SUPABASE_URL                https://<project-ref>.supabase.co
    SUPABASE_SERVICE_ROLE_KEY   service_role key (eyJ...) or secret key (sb_secret_...)
"""

import os
import json
from typing import Any, Dict, List, Optional

import httpx  # pyrefly: ignore [missing-import]
from dotenv import load_dotenv  # pyrefly: ignore [missing-import]

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL", "").strip()
SUPABASE_SERVICE_ROLE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "").strip()

_client: Optional["SupabaseClient"] = None


class SupabaseClient:
    """Async client for Supabase's PostgREST API (/rest/v1)."""

    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url.rstrip("/") + "/rest/v1"
        self.headers = {
            "apikey": api_key,
            "Content-Type": "application/json",
        }
        # Legacy keys are JWTs and go in Authorization too. New sb_secret_
        # keys are not JWTs and must only be sent as `apikey`.
        if api_key.startswith("eyJ"):
            self.headers["Authorization"] = f"Bearer {api_key}"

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
        result = await self._request("GET", f"/{table}", params=params, extra_headers=extra or None)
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
            "POST", f"/{table}", json_body=records, extra_headers=extra or None
        )

    # ── UPSERT (INSERT ... ON CONFLICT DO UPDATE) ───────────────────────

    async def upsert(
        self,
        table: str,
        records: List[Dict[str, Any]],
        on_conflict: Optional[str] = None,
        return_representation: bool = True,
    ) -> Dict[str, Any]:
        prefer = "resolution=merge-duplicates"
        prefer += ",return=representation" if return_representation else ",return=minimal"
        params = {"on_conflict": on_conflict} if on_conflict else None
        return await self._request(
            "POST", f"/{table}", params=params, json_body=records, extra_headers={"Prefer": prefer}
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
            "PATCH", f"/{table}", params=params, json_body=data, extra_headers=extra or None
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
            "DELETE", f"/{table}", params=params, extra_headers=extra or None
        )

    # ── RPC (Stored Procedures / Functions) ─────────────────────────────

    async def rpc(
        self,
        function_name: str,
        params: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        return await self._request(
            "POST", f"/rpc/{function_name}", json_body=params or {}
        )


def get_client() -> SupabaseClient:
    global _client
    if _client is None:
        if not SUPABASE_URL or not SUPABASE_SERVICE_ROLE_KEY:
            raise RuntimeError("SUPABASE_URL / SUPABASE_SERVICE_ROLE_KEY environment variables are not set")
        _client = SupabaseClient(SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY)
    return _client
