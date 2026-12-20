"""Aplikasi FastAPI v2. Jalankan dari akar repo: `uvicorn api.main:app --reload`."""
from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.ratelimit import RateLimiter, RateLimitMiddleware
from api.routes import router
from api.settings import Settings, get_settings
from api.store import Store


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    app = FastAPI(
        title="Location Intelligence API (v2)",
        version="2.0.0-dev",
        description="Skor prospek lokasi usaha per sel H3. Hanya baca; data dari snapshot pipeline offline.",
    )
    app.add_middleware(RateLimitMiddleware, limiter=RateLimiter(settings.rate_limit_per_minute),
                       trust_proxy=settings.trust_proxy)
    app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origin_list,
                       allow_methods=["GET", "POST"], allow_headers=["Content-Type"])
    app.state.store = Store.load(Path(settings.snapshot_dir))
    app.include_router(router)
    return app


app = create_app()
