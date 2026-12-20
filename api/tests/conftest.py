"""Fixture tes API: snapshot kota sintetis `uji` di folder sementara (ADR 0010).

Tes tidak butuh database. Snapshot ditulis sekali per sesi tes.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from api.tests.fixture_city import CATEGORIES, CENTER, CITY_CELLS, SCORING, write  # noqa: E402

__all__ = ["CATEGORIES", "CENTER", "CITY_CELLS", "SCORING"]


@pytest.fixture(scope="session")
def snapshot_dir(tmp_path_factory) -> Path:
    root = tmp_path_factory.mktemp("snapshots")
    write(root)
    return root


@pytest.fixture
def make_client(snapshot_dir):
    from fastapi.testclient import TestClient

    from api.main import create_app
    from api.settings import Settings

    def _make(**kw) -> TestClient:
        kw.setdefault("rate_limit_per_minute", 1000)
        return TestClient(create_app(Settings(snapshot_dir=str(snapshot_dir), **kw)))

    return _make


@pytest.fixture
def client(make_client):
    return make_client()
