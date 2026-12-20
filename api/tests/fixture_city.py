"""Kota sintetis `uji` untuk tes API dan E2E.

Dipakai oleh api/tests/conftest.py, dan bisa dijalankan langsung untuk menulis snapshot E2E:

    python -m api.tests.fixture_city <folder_snapshot>

Menulis snapshot kota `uji` ke `<folder_snapshot>/uji/` dengan format yang sama seperti tahap pipeline `export`.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import h3
import numpy as np
import pandas as pd
from shapely.geometry import mapping, shape

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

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
        pois.append({"source": "overture", "source_id": f"ov{j}", "name": f"Kopi {j}", "category": "kopi",
                     "raw_category": "coffee_shop", "confidence": 0.9, "lon": lon + 1e-4, "lat": lat, "h3": cell})
        feat["poi_kopi"][i] += 1
    t = CellTable(
        cells=np.array(ALL_CELLS, dtype=object), in_city=in_city, population=feat["population"],
        road_score=feat["road_score"], major_road_m=feat["major_road_m"], poi_total=feat["poi_total"].astype(float),
        poi_by_category={"kopi": feat["poi_kopi"].astype(float), "minimarket": feat["poi_minimarket"].astype(float)},
        generators={"kantor": feat["gen_kantor"].astype(float)},
        overture_total=feat["overture_total"].astype(float), overture_low_conf=feat["overture_low_conf"].astype(float),
    )
    return feat, in_city, pois, t


def write(root: Path) -> CellTable:
    """Tulis snapshot kota `uji` ke `root/uji/`."""
    from pipeline.stages.export import write_snapshot

    feat, in_city, pois, t = _dataset()
    meta = {
        "slug": "uji", "name": "Kota Uji", "h3_res": 9, "display_res": 8, "snapshot_date": "2026-12-20",
        "boundary": mapping(shape(h3.cells_to_geo(CITY_CELLS))),
        "config": {
            "categories": {s: {"label": c.label, "data_quality": c.data_quality, "catchment_k": c.catchment_k,
                               "weights": c.weights, "generators": list(c.generators)}
                           for s, c in CATEGORIES.items()},
            "demand_generators": ["kantor"], "scoring": SCORING,
            "sources": [{"nama": "Sumber uji", "lisensi": "CC0", "dipakai_untuk": "tes"}],
        },
        "stats": {},
    }
    cells = pd.DataFrame({"h3": ALL_CELLS, "in_city": in_city, **feat,
                          "desa": ["Desa Uji" if x else None for x in in_city], "kecamatan": "Kec Uji"})
    rows = []
    for slug, cat in CATEGORIES.items():
        cs = score_category(t, cat, SCORING)
        for i, cell in enumerate(ALL_CELLS):
            s = int(cs.score[i])
            rows.append({"h3": cell, "category": slug, "score": s, "label": label(s, SCORING["labels"]),
                         "data_quality": cs.quality[i], "factors": json.dumps(factor_breakdown(cs, i, cat.weights))})
    write_snapshot(Path(root) / "uji", meta, cells, pd.DataFrame(rows), pd.DataFrame(pois))
    return t


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Pakai: python -m api.tests.fixture_city <folder_snapshot>")
    write(Path(sys.argv[1]))
    print(f"Snapshot kota uji ditulis ke {sys.argv[1]}/uji")
