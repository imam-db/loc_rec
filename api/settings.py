"""Konfigurasi API dari variabel lingkungan (spec v2 §5.10)."""
from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Folder berisi snapshot per kota (ADR 0010). Relatif terhadap folder kerja, atau absolut.
    snapshot_dir: str = "snapshots"
    # Dipisah koma, mis. "http://localhost:3000,https://demo.example.com"
    cors_origins: str = "http://localhost:3000"
    rate_limit_per_minute: int = 60
    # Pakai X-Forwarded-For untuk IP klien (aktifkan hanya bila API berada di belakang proxy tepercaya).
    trust_proxy: bool = False

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
