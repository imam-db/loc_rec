"""Tes format snapshot (ADR 0010): fixture dan snapshot yang di-commit bisa dimuat API."""
from pathlib import Path

import pytest

from api.store import CitySnapshot, Store
from api.tests.conftest import CITY_CELLS

REPO_SNAPSHOTS = Path(__file__).resolve().parents[2] / "snapshots"


def test_fixture_snapshot_roundtrip(snapshot_dir):
    c = CitySnapshot.load(snapshot_dir / "uji")
    assert c.slug == "uji" and set(c.config["categories"]) == {"kopi", "minimarket"}
    assert int(c.cells.in_city.sum()) == len(CITY_CELLS)
    assert len(c.city_scores("kopi")) == len(CITY_CELLS)
    assert (c.pois.category == "kopi").all()


@pytest.mark.skipif(not REPO_SNAPSHOTS.exists(), reason="belum ada snapshot di repo")
def test_committed_snapshots_load():
    store = Store.load(REPO_SNAPSHOTS)
    assert store.cities, "snapshots/ ada tetapi tidak berisi kota"
    for c in store.all():
        assert c.cells.in_city.any()
        for slug in c.config["categories"]:
            s = c.city_scores(slug)
            assert len(s) == int(c.cells.in_city.sum())
            assert s.score.between(0, 100).all()
        assert (REPO_SNAPSHOTS / c.slug / "LISENSI.md").exists()
