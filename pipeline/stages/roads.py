"""Tahap 4: jaringan jalan OSM per sel H3.

- road_score: panjang jalan (meter) di dalam sel, dikali bobot kelas jalan.
- road_length_m: panjang jalan tanpa bobot.
- major_road_m: jarak pusat sel ke jalan utama terdekat (meter).

Panjang dihitung dengan memotong tiap ruas menjadi segmen pendek (<= step_m) lalu
memasukkan tiap segmen ke sel tempat titik tengahnya berada. Ini jauh lebih cepat
daripada memotong geometri dengan poligon sel, dengan galat kecil di tepi sel.

Keluaran: roads_hex.parquet
"""
from __future__ import annotations

import logging

import h3
import numpy as np
import pandas as pd
from shapely import STRtree, points
from shapely.geometry import LineString

from pipeline import fetch
from pipeline.config import CityConfig
from pipeline.geo import cells_covering, metric_transformer
from pipeline.stages.boundary import load_city

log = logging.getLogger(__name__)

STEP_M = 20.0


def segment_lengths(xs_m: np.ndarray, ys_m: np.ndarray, step_m: float = STEP_M):
    """Pecah polyline (koordinat meter) jadi segmen <= step_m.

    Mengembalikan (indeks segmen asal, fraksi posisi titik tengah, panjang) untuk tiap potongan.
    """
    seg_idx, frac, length = [], [], []
    for i in range(len(xs_m) - 1):
        d = float(np.hypot(xs_m[i + 1] - xs_m[i], ys_m[i + 1] - ys_m[i]))
        if d == 0:
            continue
        n = max(1, int(np.ceil(d / step_m)))
        seg_idx.extend([i] * n)
        frac.extend(((np.arange(n) + 0.5) / n).tolist())
        length.extend([d / n] * n)
    return np.array(seg_idx, dtype=int), np.array(frac), np.array(length)


def way_cell_lengths(lon: np.ndarray, lat: np.ndarray, tf, res: int) -> dict[str, float]:
    """Panjang (meter) sebuah ruas jalan per sel H3."""
    xs, ys = tf.transform(lon, lat)
    idx, frac, length = segment_lengths(np.asarray(xs), np.asarray(ys))
    if len(idx) == 0:
        return {}
    mid_lon = lon[idx] + (lon[idx + 1] - lon[idx]) * frac
    mid_lat = lat[idx] + (lat[idx + 1] - lat[idx]) * frac
    out: dict[str, float] = {}
    for x, y, l in zip(mid_lon, mid_lat, length):
        c = h3.latlng_to_cell(y, x, res)
        out[c] = out.get(c, 0.0) + l
    return out


def _query(cfg: CityConfig) -> str:
    o = cfg.osm
    classes = "|".join(sorted(cfg.roads["weights"]))
    return f"""[out:json][timeout:300];
rel["boundary"="administrative"]["name"="{o['city_name']}"]["admin_level"="{o['city_admin_level']}"];
map_to_area->.a;
way["highway"~"^({classes})$"](area.a);
out geom tags;"""


def run(cfg: CityConfig, *, refresh: bool = False) -> dict:
    city = load_city(cfg)
    data = fetch.overpass(_query(cfg), cfg.raw_dir / "osm_roads.json", refresh=refresh)
    weights = cfg.roads["weights"]
    major_classes = set(cfg.roads["major"])
    tf = metric_transformer(cfg.roads["metric_crs"])

    weighted: dict[str, float] = {}
    plain: dict[str, float] = {}
    major_lines = []
    n_ways = 0
    for el in data["elements"]:
        if el.get("type") != "way" or "geometry" not in el:
            continue
        hw = el.get("tags", {}).get("highway")
        if hw not in weights:
            continue
        n_ways += 1
        lon = np.array([p["lon"] for p in el["geometry"]])
        lat = np.array([p["lat"] for p in el["geometry"]])
        for c, l in way_cell_lengths(lon, lat, tf, cfg.h3_res).items():
            plain[c] = plain.get(c, 0.0) + l
            weighted[c] = weighted.get(c, 0.0) + l * weights[hw]
        if hw in major_classes and len(lon) >= 2:
            xs, ys = tf.transform(lon, lat)
            major_lines.append(LineString(zip(xs, ys)))

    cells = cells_covering(city, cfg.h3_res)
    centers = np.array([h3.cell_to_latlng(c) for c in cells])  # (lat, lon)
    cx, cy = tf.transform(centers[:, 1], centers[:, 0])
    if major_lines:
        tree = STRtree(major_lines)
        pts = points(cx, cy)
        nearest = tree.nearest(pts)
        major_m = np.array([pts[i].distance(major_lines[j]) for i, j in enumerate(nearest)])
    else:
        major_m = np.full(len(cells), np.nan)

    df = pd.DataFrame({
        "h3": cells,
        "road_length_m": [plain.get(c, 0.0) for c in cells],
        "road_score": [weighted.get(c, 0.0) for c in cells],
        "major_road_m": major_m,
    })
    df.to_parquet(cfg.data_dir / "roads_hex.parquet", index=False)

    outside = sum(v for c, v in plain.items() if c not in set(cells))
    stats = {
        "ruas_jalan": n_ways,
        "ruas_jalan_utama": len(major_lines),
        "panjang_jalan_km": round(float(sum(plain.values())) / 1000, 1),
        "panjang_di_luar_sel_kota_km": round(float(outside) / 1000, 2),
        "sel_h3": len(cells),
        "sel_tanpa_jalan": int((df.road_length_m == 0).sum()),
    }
    log.info("Jalan: %s", stats)
    return stats
