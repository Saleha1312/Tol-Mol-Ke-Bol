"""Require a logged-in Supabase user on API routes.

The frontend sends the user's Supabase access token as
`Authorization: Bearer <token>`. Supabase signs these tokens with an
asymmetric key and publishes the public half at
`/auth/v1/.well-known/jwks.json`, so we check the signature here, without
asking Supabase on every request. That keeps search working while Supabase
is slow or down (the keys are cached; see AGENTS.md).

If a token was signed some other way (for example the legacy shared
secret), we fall back to asking Supabase Auth who it belongs to.

Admin routes use `require_admin`, which also checks the user's Supabase id
against the ADMIN_USER_IDS environment variable (comma-separated).
"""

import asyncio
import hashlib
import os
import time
from typing import Any, Dict, Optional, Set, Tuple

import httpx  # pyrefly: ignore [missing-import]
import jwt  # pyrefly: ignore [missing-import]
from fastapi import Depends, Header, HTTPException  # pyrefly: ignore [missing-import]

from supabase_client import SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY

_BASE = (SUPABASE_URL or "").rstrip("/")
_ISSUER = f"{_BASE}/auth/v1"
_JWKS_TTL = 3600.0       # refresh the public keys hourly
_JWKS_RETRY = 30.0       # after a failed fetch, wait before trying again
_REMOTE_TTL = 60.0       # trust a remotely checked token this long
_CACHE_MAX = 5000
_CLOCK_LEEWAY = 10       # seconds our clock may differ from Supabase's, or fresh logins fail

_keys: Dict[str, Any] = {}          # kid -> public key
_keys_fetched_at = 0.0
_keys_failed_at = 0.0
_keys_lock = asyncio.Lock()
_remote_ok: Dict[str, Tuple[float, Dict[str, Any]]] = {}  # token hash -> (trusted until, user)


def _unauthorized(detail: str = "Please log in to use Tol Mol Ke Bol.") -> HTTPException:
    return HTTPException(status_code=401, detail=detail, headers={"WWW-Authenticate": "Bearer"})


def _unavailable() -> HTTPException:
    return HTTPException(status_code=503, detail="Login is temporarily unavailable.")


async def _refresh_keys(force: bool = False) -> None:
    """Load Supabase's public signing keys. Keeps the old ones if the fetch fails."""
    global _keys, _keys_fetched_at, _keys_failed_at
    now = time.time()
    if not force and _keys and now - _keys_fetched_at < _JWKS_TTL:
        return
    if now - _keys_failed_at < _JWKS_RETRY:
        return
    async with _keys_lock:
        if not force and _keys and time.time() - _keys_fetched_at < _JWKS_TTL:
            return
        try:
            async with httpx.AsyncClient(timeout=3.0) as client:
                resp = await client.get(f"{_ISSUER}/.well-known/jwks.json")
            resp.raise_for_status()
            keys = {}
            for jwk in resp.json().get("keys", []):
                # Public keys only: never accept a shared-secret (oct) key here.
                if jwk.get("kid") and jwk.get("kty") in ("EC", "RSA", "OKP"):
                    keys[jwk["kid"]] = jwt.PyJWK(jwk).key
            _keys = keys
            _keys_fetched_at = time.time()
        except Exception:
            _keys_failed_at = time.time()


def _user_from_claims(claims: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "id": claims.get("sub"),
        "email": claims.get("email"),
        "user_metadata": claims.get("user_metadata") or {},
    }


async def _verify_locally(token: str, kid: str, alg: str) -> Optional[Dict[str, Any]]:
    """Check the token's signature with Supabase's public key.

    Returns the user, raises 401 for a bad or expired token, or returns
    None when no public key is available to decide.
    """
    await _refresh_keys()
    if kid not in _keys:
        await _refresh_keys(force=True)  # key rotation
    key = _keys.get(kid)
    if key is None:
        return None
    try:
        claims = jwt.decode(
            token,
            key=key,
            algorithms=[alg],
            audience="authenticated",
            issuer=_ISSUER,
            leeway=_CLOCK_LEEWAY,
            options={"require": ["exp", "sub"]},
        )
    except jwt.ExpiredSignatureError:
        raise _unauthorized("Your session has expired. Please log in again.")
    except jwt.InvalidTokenError:
        raise _unauthorized()
    return _user_from_claims(claims)


def _expiry(token: str) -> float:
    """The token's own expiry time, or 0 if it can't be read. Doesn't verify it."""
    try:
        return float(jwt.decode(token, options={"verify_signature": False})["exp"])
    except (jwt.InvalidTokenError, KeyError, TypeError, ValueError):
        return 0.0


async def _verify_remotely(token: str) -> Dict[str, Any]:
    """Ask Supabase Auth who the token belongs to (fallback path)."""
    cache_key = hashlib.sha256(token.encode()).hexdigest()
    now = time.time()
    hit = _remote_ok.get(cache_key)
    if hit and now < hit[0]:
        return hit[1]
    if not SUPABASE_SERVICE_ROLE_KEY:
        raise _unavailable()
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(
                f"{_ISSUER}/user",
                headers={"apikey": SUPABASE_SERVICE_ROLE_KEY, "Authorization": f"Bearer {token}"},
            )
    except httpx.HTTPError:
        raise _unavailable()
    if resp.status_code >= 500:
        raise _unavailable()
    if resp.status_code != 200:
        raise _unauthorized("Your session has expired. Please log in again.")
    user = resp.json()
    if not user.get("id"):
        raise _unauthorized()
    if len(_remote_ok) >= _CACHE_MAX:
        _remote_ok.clear()
    # Never trust a cached answer past the token's own expiry.
    _remote_ok[cache_key] = (min(now + _REMOTE_TTL, _expiry(token)), user)
    return user


async def require_user(authorization: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    """FastAPI dependency: returns the logged-in Supabase user or raises 401."""
    if not authorization or not authorization.lower().startswith("bearer "):
        raise _unauthorized()
    token = authorization.split(" ", 1)[1].strip()
    if not token:
        raise _unauthorized()
    if not _BASE:
        # Can't verify anyone: fail closed rather than open.
        raise _unavailable()

    try:
        header = jwt.get_unverified_header(token)
    except jwt.InvalidTokenError:
        raise _unauthorized()

    alg = header.get("alg", "")
    kid = header.get("kid")
    if kid and alg in ("ES256", "RS256", "EdDSA"):
        user = await _verify_locally(token, kid, alg)
        if user is not None:
            return user
    return await _verify_remotely(token)


def _admin_user_ids() -> Set[str]:
    raw = os.getenv("ADMIN_USER_IDS", "")
    return {part.strip().lower() for part in raw.split(",") if part.strip()}


async def require_admin(user: Dict[str, Any] = Depends(require_user)) -> Dict[str, Any]:
    """FastAPI dependency: returns the logged-in admin, else raises 401 or 403.

    Admins are listed by Supabase user id, not by email: "Confirm email" is
    off, so anyone can sign up with an address they don't own. Supabase
    assigns the id and users can't choose or change it. If ADMIN_USER_IDS is
    unset or empty, nobody is an admin.
    """
    if str(user.get("id") or "").lower() not in _admin_user_ids():
        raise HTTPException(status_code=403, detail="This account is not allowed to use the admin dashboard.")
    return user
