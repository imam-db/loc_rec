"""Koneksi database (SQLAlchemy Core, hanya baca)."""
from __future__ import annotations

from collections.abc import Iterator
from functools import lru_cache

from sqlalchemy import Connection, Engine, create_engine

from api.settings import get_settings


def _sqlalchemy_url(url: str) -> str:
    # Terima "postgresql://" atau "postgres://" dan pakai driver psycopg2.
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            return "postgresql+psycopg2://" + url[len(prefix):]
    return url


@lru_cache
def get_engine() -> Engine:
    return create_engine(_sqlalchemy_url(get_settings().database_url), pool_pre_ping=True, pool_size=5)


def get_conn() -> Iterator[Connection]:
    with get_engine().connect() as conn:
        yield conn
