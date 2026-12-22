"""Request size and rate limits, applied before any handler runs.

Counters live in memory, so they are per process. Running several replicas multiplies the limits.
"""

from __future__ import annotations

import ipaddress
import math
import time
from collections import deque

from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.config import Settings

# Audits can carry up to 8 files as base64 inside JSON. Nothing else needs a large body.
MAX_AUDIT_BODY_BYTES = 32 * 1024 * 1024
MAX_OTHER_BODY_BYTES = 2 * 1024 * 1024
_MAX_TRACKED_CLIENTS = 20_000


class SlidingWindow:
    """Counts events per key over a time window."""

    def __init__(self, seconds: float) -> None:
        self.seconds = seconds
        self._events: dict[str, deque[float]] = {}

    def retry_after(self, key: str, limit: int) -> int:
        """Return 0 if one more event is allowed, else the seconds to wait."""
        now = time.monotonic()
        events = self._events.get(key)
        while events and events[0] <= now - self.seconds:
            events.popleft()
        if not events or len(events) < limit:
            return 0
        return max(1, math.ceil(events[0] + self.seconds - now))

    def add(self, key: str) -> None:
        """Record one event."""
        now = time.monotonic()
        if key not in self._events and len(self._events) >= _MAX_TRACKED_CLIENTS:
            cutoff = now - self.seconds
            self._events = {k: v for k, v in self._events.items() if v and v[-1] > cutoff}
            if len(self._events) >= _MAX_TRACKED_CLIENTS:
                self._events.pop(next(iter(self._events)))
        self._events.setdefault(key, deque()).append(now)


class LimitsMiddleware:
    """Refuses oversized bodies (413) and callers who send too many requests (429)."""

    def __init__(self, app: ASGIApp, settings: Settings) -> None:
        self.app = app
        self.settings = settings
        self._requests = SlidingWindow(60)
        self._audits = SlidingWindow(60)
        self._all_audits = SlidingWindow(3600)

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or not scope["path"].startswith("/api/"):
            await self.app(scope, receive, send)
            return

        path = scope["path"]
        is_audit = scope["method"] == "POST" and (
            "/audit/" in path or path.startswith("/api/v1/demos/")
        )
        is_full_audit = is_audit and not path.endswith("/batch-csv")

        if wait := self._check_rate(self._client_key(scope), is_audit, is_full_audit):
            await JSONResponse(
                {"detail": f"Too many requests. Try again in {wait} seconds."},
                status_code=429,
                headers={"Retry-After": str(wait)},
            )(scope, receive, send)
            return

        limit = MAX_AUDIT_BODY_BYTES if is_audit else MAX_OTHER_BODY_BYTES
        await self._run_with_body_limit(scope, receive, send, limit)

    def _check_rate(self, client: str, is_audit: bool, is_full_audit: bool) -> int:
        """Return the seconds to wait, or 0 after counting the request."""
        checks = [(self._requests, client, self.settings.themis_requests_per_minute)]
        if is_audit:
            checks.append((self._audits, client, self.settings.themis_audits_per_minute))
        if is_full_audit:
            checks.append((self._all_audits, "all", self.settings.themis_total_audits_per_hour))
        wait = max(window.retry_after(key, limit) for window, key, limit in checks)
        if wait == 0:
            for window, key, _ in checks:
                window.add(key)
        return wait

    def _client_key(self, scope: Scope) -> str:
        """Identify the caller by IP address. IPv6 callers are grouped by /64 network."""
        host = scope["client"][0] if scope.get("client") else "unknown"
        if self.settings.railway_environment_id:
            # Set by Railway's proxy, which replaces any value the caller sends
            headers = dict(scope["headers"])
            host = headers.get(b"x-real-ip", host.encode()).decode("latin-1").strip()
        try:
            address = ipaddress.ip_address(host)
        except ValueError:
            return host[:64]
        if address.version == 6:
            return str(ipaddress.ip_network(f"{address}/64", strict=False))
        return str(address)

    async def _run_with_body_limit(
        self, scope: Scope, receive: Receive, send: Send, limit: int
    ) -> None:
        too_large = JSONResponse(
            {"detail": f"Request is larger than {limit // (1024 * 1024)} MB."}, status_code=413
        )
        declared = dict(scope["headers"]).get(b"content-length", b"")
        if declared.isdigit() and int(declared) > limit:
            await too_large(scope, receive, send)
            return

        # Collected here because a caller can omit or understate Content-Length
        messages: deque[Message] = deque()
        size = 0
        while True:
            message = await receive()
            messages.append(message)
            size += len(message.get("body", b""))
            if size > limit:
                await too_large(scope, receive, send)
                return
            if message["type"] != "http.request" or not message.get("more_body"):
                break

        async def replay() -> Message:
            return messages.popleft() if messages else await receive()

        await self.app(scope, replay, send)
