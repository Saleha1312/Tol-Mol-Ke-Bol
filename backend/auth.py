"""Require a logged-in Supabase user on API routes.

The frontend sends the user's Supabase access token as
`Authorization: Bearer <token>`. We ask Supabase Auth who it belongs to
(GET /auth/v1/user) and remember the answer briefly, so a search doesn't
pay for a round trip on every request.
"""

import hashlib
import time
from typing import Any, Dict, Optional, Tuple

import httpx  # pyrefly: ignore [missing-import]
from fastapi import Header, HTTPException  # pyrefly: ignore [missing-import]

from supabase_client import SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY

_CACHE_TTL = 60.0  # seconds a verified token is trusted without re-checking
_CACHE_MAX = 5000
_verified: Dict[str, Tuple[float, Dict[str, Any]]] = {}


def _unauthorized(detail: str = "Please log in to use Tol Mol Ke Bol.") -> HTTPException:
    return HTTPException(status_code=401, detail=detail, headers={"WWW-Authenticate": "Bearer"})


async def require_user(authorization: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    """FastAPI dependency: returns the Supabase user or raises 401."""
    if not authorization or not authorization.lower().startswith("bearer "):
        raise _unauthorized()
    token = authorization.split(" ", 1)[1].strip()
    if not token:
        raise _unauthorized()

    key = hashlib.sha256(token.encode()).hexdigest()
    now = time.time()
    hit = _verified.get(key)
    if hit and now - hit[0] < _CACHE_TTL:
        return hit[1]

    if not SUPABASE_URL or not SUPABASE_SERVICE_ROLE_KEY:
        # Can't verify anyone: fail closed rather than open.
        raise HTTPException(status_code=503, detail="Login is temporarily unavailable.")

    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(
                f"{SUPABASE_URL.rstrip('/')}/auth/v1/user",
                headers={"apikey": SUPABASE_SERVICE_ROLE_KEY, "Authorization": f"Bearer {token}"},
            )
    except httpx.HTTPError:
        raise HTTPException(status_code=503, detail="Login is temporarily unavailable.")

    if resp.status_code != 200:
        raise _unauthorized("Your session has expired. Please log in again.")
    user = resp.json()
    if not user.get("id"):
        raise _unauthorized()

    if len(_verified) >= _CACHE_MAX:
        _verified.clear()
    _verified[key] = (now, user)
    return user
