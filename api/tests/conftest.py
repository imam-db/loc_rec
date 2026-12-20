"""Fixture PostGIS kecil untuk tes API.

Butuh TEST_DATABASE_URL yang menunjuk ke database khusus tes (nama database harus memuat "test").
Tes dilewati bila variabel itu tidak di-set. Fixture hanya mengganti data kota sintetis `uji`.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

TEST_URL = os.environ.get("TEST_DATABASE_URL")
if not TEST_URL:
    pytest.skip("TEST_DATABASE_URL belum di-set; tes API dilewati", allow_module_level=True)
os.environ["DATABASE_URL"] = TEST_URL
os.environ.setdefault("RATE_LIMIT_PER_MINUTE", "1000")

from api.tests.fixture_city import (  # noqa: E402
    CATEGORIES, CENTER, CITY_CELLS, SCORING, check_test_url, seed,
)

__all__ = ["CATEGORIES", "CENTER", "CITY_CELLS", "SCORING", "TEST_URL"]
check_test_url(TEST_URL)


@pytest.fixture(scope="session")
def seeded_db():
    return seed(TEST_URL)


@pytest.fixture
def client(seeded_db):
    from fastapi.testclient import TestClient

    from api.main import create_app
    from api.settings import Settings

    return TestClient(create_app(Settings(database_url=TEST_URL, rate_limit_per_minute=1000)))
