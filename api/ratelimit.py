"""Pembatasan laju sederhana di memori, per IP (spec v2 §5.8). Tanpa Redis (ADR 0007).

Jendela geser 60 detik. Cukup untuk satu proses demo; bila API dijalankan dengan banyak
worker, tiap worker punya hitungan sendiri.
"""
from __future__ import annotations

import time
from collections import defaultdict, deque

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

EXEMPT_PATHS = {"/api/v1/health", "/docs", "/openapi.json"}


class RateLimiter:
    def __init__(self, per_minute: int, window_s: float = 60.0):
        self.per_minute = per_minute
        self.window_s = window_s
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def hit(self, key: str, now: float | None = None) -> float | None:
        """Catat satu permintaan. Kembalikan detik tunggu bila melewati batas, None bila boleh."""
        now = time.monotonic() if now is None else now
        q = self._hits[key]
        while q and now - q[0] >= self.window_s:
            q.popleft()
        if len(q) >= self.per_minute:
            return self.window_s - (now - q[0])
        q.append(now)
        return None


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, limiter: RateLimiter, trust_proxy: bool = False):
        super().__init__(app)
        self.limiter = limiter
        self.trust_proxy = trust_proxy

    def client_ip(self, request: Request) -> str:
        if self.trust_proxy and (fwd := request.headers.get("x-forwarded-for")):
            return fwd.split(",")[0].strip()
        return request.client.host if request.client else "unknown"

    async def dispatch(self, request: Request, call_next):
        if request.url.path in EXEMPT_PATHS or request.method == "OPTIONS":
            return await call_next(request)
        wait = self.limiter.hit(self.client_ip(request))
        if wait is not None:
            return JSONResponse({"detail": "Terlalu banyak permintaan. Coba lagi sebentar lagi."},
                                status_code=429, headers={"Retry-After": str(int(wait) + 1)})
        return await call_next(request)
