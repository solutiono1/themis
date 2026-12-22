"""Work out which workspace a request may use.

Signed-in users send their Supabase access token, which is checked with Supabase. Guests send a
random workspace ID that only their browser knows. Account workspaces can never be reached by
naming them in a header.
"""

from __future__ import annotations

import hashlib
import re
import time
import uuid

import httpx
from fastapi import Header, HTTPException, Response

from app.config import settings

_GUEST_WORKSPACE = re.compile(r"ws_[A-Za-z0-9_-]{16,61}")
_TOKEN_CACHE_SECONDS = 60
_TOKEN_CACHE_MAX = 1000
_token_cache: dict[str, tuple[float, str]] = {}


async def _supabase_user_id(token: str) -> str:
    """Ask Supabase who owns this access token. Raises HTTP 401 if it is not valid."""
    if not settings.supabase_url or not settings.supabase_publishable_key:
        raise HTTPException(status_code=503, detail="Account sign-in is not configured")

    cache_key = hashlib.sha256(token.encode("utf-8")).hexdigest()
    cached = _token_cache.get(cache_key)
    if cached and cached[0] > time.monotonic():
        return cached[1]

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(
                f"{settings.supabase_url.rstrip('/')}/auth/v1/user",
                headers={
                    "apikey": settings.supabase_publishable_key,
                    "Authorization": f"Bearer {token}",
                },
            )
        if resp.status_code in {400, 401, 403}:
            raise HTTPException(status_code=401, detail="Your session has expired. Sign in again.")
        resp.raise_for_status()
        user_id = str(uuid.UUID(str(resp.json()["id"])))
    except (httpx.HTTPError, KeyError, TypeError, ValueError) as exc:
        raise HTTPException(status_code=503, detail="Could not check your sign-in") from exc

    if len(_token_cache) >= _TOKEN_CACHE_MAX:
        _token_cache.clear()
    _token_cache[cache_key] = (time.monotonic() + _TOKEN_CACHE_SECONDS, user_id)
    return user_id


async def resolve_workspace(
    response: Response,
    authorization: str | None = Header(default=None),
    x_themis_workspace: str | None = Header(default=None, alias="X-Themis-Workspace"),
) -> str:
    """Return the caller's workspace ID and echo guest IDs back in the response."""
    if authorization:
        scheme, _, token = authorization.partition(" ")
        if scheme.lower() != "bearer" or not token.strip():
            raise HTTPException(status_code=401, detail="Expected a Bearer token")
        user_id = await _supabase_user_id(token.strip())
        # Same format the frontend used before, so existing accounts keep their cases.
        return f"usr_{user_id.replace('-', '')[:28]}"

    if not x_themis_workspace:
        workspace = f"ws_{uuid.uuid4().hex}"
    elif _GUEST_WORKSPACE.fullmatch(x_themis_workspace):
        workspace = x_themis_workspace
    else:
        raise HTTPException(
            status_code=401,
            detail="Invalid guest workspace. Use 'ws_' plus at least 16 random characters, "
            "or sign in to reach an account workspace.",
        )
    response.headers["X-Themis-Workspace"] = workspace
    return workspace
