"""Fixture PostGIS kecil untuk tes API.

Butuh TEST_DATABASE_URL yang menunjuk ke database khusus tes (nama database harus memuat "test").
Tes dilewati bila variabel itu tidak di-set. Fixture hanya mengganti data kota sintetis `uji`.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import h3
import numpy as np
import pytest
from shapely.geometry import MultiPolygon, Polygon, shape

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

TEST_URL = os.environ.get("TEST_DATABASE_URL")
if not TEST_URL:
    pytest.skip("TEST_DATABASE_URL belum di-set; tes API dilewati", allow_module_level=True)
if "test" not in TEST_URL.rsplit("/", 1)[-1]:
    raise RuntimeError("TEST_DATABASE_URL harus menunjuk database yang namanya memuat 'test'")
os.environ["DATABASE_URL"] = TEST_URL
os.environ.setdefault("RATE_LIMIT_PER_MINUTE", "1000")

from pipeline.config import Category  # noqa: E402
from pipeline.scoring import CellTable, factor_breakdown, label, score_category  # noqa: E402

CENTER = h3.latlng_to_cell(-8.65, 115.22, 9)
CITY_CELLS = sorted(h3.grid_disk(CENTER, 3))           # 37 sel di dalam kota
ALL_CELLS = sorted(h3.grid_disk(CENTER, 4))            # + cincin tepi di luar kota
WEIGHTS = {"populasi": 0.25, "kejenuhan": 0.25, "aktivitas": 0.20, "pembangkit": 0.20, "akses": 0.10}
CATEGORIES = {
    "kopi": Category("kopi", "Kedai kopi", (), (), "normal", 1, WEIGHTS, ("kantor",)),
    "minimarket": Category("minimarket", "Minimarket", (), (), "diduga_kurang", 1, WEIGHTS, ("kantor",)),
}
SCORING = {"saturation_smoothing": 500, "labels": {"rendah_di_bawah": 40, "tinggi_mulai": 70},
           "data_quality": {"min_pois": 5}, "multi_branch": {"cannibalization": 1.0, "max_branches": 5}}


def _dataset():
    rng = np.random.default_rng(42)
    n = len(ALL_CELLS)
    in_city = np.isin(ALL_CELLS, CITY_CELLS)
    feat = {
        "population": np.where(in_city, rng.integers(100, 1500, n), 0).astype(float),
        "road_score": rng.uniform(0, 3000, n), "road_length_m": rng.uniform(0, 3000, n),
        "major_road_m": rng.uniform(0, 1500, n), "poi_total": rng.integers(3, 30, n),
        "poi_kopi": np.zeros(n, int), "poi_minimarket": rng.integers(0, 2, n), "gen_kantor": rng.integers(0, 4, n),
        "overture_total": rng.integers(3, 20, n), "overture_low_conf": np.zeros(n, int),
    }
    pois = []
    # Kedai kopi di sekitar pusat dan di beberapa sel tepi.
    for j, cell in enumerate(sorted(h3.grid_disk(CENTER, 1)) + ALL_CELLS[:5]):
        i = ALL_CELLS.index(cell)
        lat, lon = h3.cell_to_latlng(cell)
        pois.append(("overture", f"ov{j}", f"Kopi {j}", "kategori", "kopi", "coffee_shop", 0.9, cell, lon + 1e-4, lat))
        feat["poi_kopi"][i] += 1
    t = CellTable(
        cells=np.array(ALL_CELLS, dtype=object), in_city=in_city, population=feat["population"],
        road_score=feat["road_score"], major_road_m=feat["major_road_m"], poi_total=feat["poi_total"].astype(float),
        poi_by_category={"kopi": feat["poi_kopi"].astype(float), "minimarket": feat["poi_minimarket"].astype(float)},
        generators={"kantor": feat["gen_kantor"].astype(float)},
        overture_total=feat["overture_total"].astype(float), overture_low_conf=feat["overture_low_conf"].astype(float),
    )
    return feat, in_city, pois, t


@pytest.fixture(scope="session")
def seeded_db():
    import psycopg2

    feat, in_city, pois, t = _dataset()
    boundary = MultiPolygon([shape(h3.cells_to_geo(CITY_CELLS))])
    config = {
        "categories": {s: {"label": c.label, "data_quality": c.data_quality, "catchment_k": c.catchment_k,
                           "weights": c.weights, "generators": list(c.generators)} for s, c in CATEGORIES.items()},
        "demand_generators": ["kantor"], "scoring": SCORING,
        "sources": [{"nama": "Sumber uji", "lisensi": "CC0", "dipakai_untuk": "tes"}],
    }
    conn = psycopg2.connect(TEST_URL)
    with conn, conn.cursor() as cur:
        cur.execute((ROOT / "api" / "schema.sql").read_text(encoding="utf-8"))
        cur.execute("DELETE FROM cities WHERE slug = 'uji'")
        cur.execute("""INSERT INTO cities (slug, name, boundary, h3_res, display_res, snapshot_date, config, stats)
                       VALUES ('uji', 'Kota Uji', ST_GeomFromText(%s, 4326), 9, 8, '2026-12-20', %s, '{}')""",
                    (boundary.wkt, json.dumps(config)))
        cur.execute("""INSERT INTO admin_areas (city_slug, level, name, population, geom)
                       VALUES ('uji', 'desa', 'Desa Uji', 10000, ST_GeomFromText(%s, 4326))""", (boundary.wkt,))
        for i, cell in enumerate(ALL_CELLS):
            counts = {k: int(feat[k][i]) for k in ("poi_kopi", "poi_minimarket", "gen_kantor",
                                                     "overture_total", "overture_low_conf")}
            cur.execute("""INSERT INTO hex_features (city_slug, h3, res, in_city, population, poi_total, road_length_m,
                           road_score, major_road_m, desa, kecamatan, counts, geom)
                           VALUES ('uji', %s, 9, %s, %s, %s, %s, %s, %s, %s, 'Kec Uji', %s, ST_GeomFromText(%s, 4326))""",
                        (cell, bool(in_city[i]), float(feat["population"][i]), int(feat["poi_total"][i]),
                         float(feat["road_length_m"][i]), float(feat["road_score"][i]), float(feat["major_road_m"][i]),
                         "Desa Uji" if in_city[i] else None, json.dumps(counts),
                         Polygon([(lng, lat) for lat, lng in h3.cell_to_boundary(cell)]).wkt))
        for slug, cat in CATEGORIES.items():
            cs = score_category(t, cat, SCORING)
            for i, cell in enumerate(ALL_CELLS):
                s = int(cs.score[i])
                cur.execute("""INSERT INTO hex_scores (city_slug, category, h3, score, label, data_quality, factors)
                               VALUES ('uji', %s, %s, %s, %s, %s, %s)""",
                            (slug, cell, s, label(s, SCORING["labels"]), cs.quality[i],
                             json.dumps(factor_breakdown(cs, i, cat.weights))))
        for p in pois:
            cur.execute("""INSERT INTO pois (city_slug, source, source_id, name, kind, category, raw_category,
                           confidence, h3, geom) VALUES ('uji', %s, %s, %s, %s, %s, %s, %s, %s,
                           ST_SetSRID(ST_MakePoint(%s, %s), 4326))""", p)
    conn.close()
    return t


@pytest.fixture
def client(seeded_db):
    from fastapi.testclient import TestClient

    from api.main import create_app
    from api.settings import Settings

    return TestClient(create_app(Settings(database_url=TEST_URL, rate_limit_per_minute=1000)))
