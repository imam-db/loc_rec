"""Tahap 3: POI dari Overture Places dan OpenStreetMap.

- Overture: semua tempat di dalam batas kota dengan confidence >= min_confidence. Setiap tempat
  diberi jenis: `kategori` (kategori usaha yang dinilai), `pembangkit` (pembangkit keramaian),
  atau `lainnya` (tetap dipakai untuk faktor aktivitas).
- OSM: hanya tag kategori usaha, sebagai pelengkap. Dibuang bila sudah ada di Overture
  (kategori sama, jarak <= dedupe_radius_m, nama mirip atau salah satu tidak bernama).

Keluaran: pois.parquet
"""
from __future__ import annotations

import logging
import re
from difflib import SequenceMatcher

import duckdb
import numpy as np
import pandas as pd

from pipeline import fetch
from pipeline.config import CityConfig
from pipeline.geo import metric_transformer, points_in, points_to_cells
from pipeline.stages.boundary import load_city

log = logging.getLogger(__name__)

COLUMNS = ["source", "source_id", "name", "kind", "category", "raw_category", "confidence",
           "source_datasets", "lon", "lat", "h3"]


# ---------- klasifikasi ----------

def overture_lookup(cfg: CityConfig) -> dict[str, tuple[str, str]]:
    """basic_category Overture -> (jenis, kategori/kelompok)."""
    lookup: dict[str, tuple[str, str]] = {}
    for slug, cat in cfg.categories.items():
        for oc in cat.overture:
            lookup[oc] = ("kategori", slug)
    for group, values in cfg.demand_generators.items():
        for oc in values:
            lookup[oc] = ("pembangkit", group)
    return lookup


def classify_overture(basic_category: str | None, lookup: dict[str, tuple[str, str]]) -> tuple[str, str | None]:
    if basic_category is None:
        return "lainnya", None
    return lookup.get(basic_category, ("lainnya", None))


def classify_osm(tags: dict, cfg: CityConfig) -> str | None:
    for slug, cat in cfg.categories.items():
        for key, value in cat.osm:
            if tags.get(key) == value:
                return slug
    return None


# ---------- deduplikasi ----------

def _norm(name: object) -> str:
    # Nama kosong bisa berupa None atau NaN (pandas 3 memakai NaN untuk string kosong).
    if not isinstance(name, str):
        return ""
    return re.sub(r"[^a-z0-9 ]", "", name.lower()).strip()


def name_similarity(a: str | None, b: str | None) -> float:
    a, b = _norm(a), _norm(b)
    if not a or not b:
        return 1.0  # tanpa nama: cukup kategori dan jarak
    if a in b or b in a:
        return 1.0
    return SequenceMatcher(None, a, b).ratio()


def osm_duplicates(osm: pd.DataFrame, ov: pd.DataFrame, *, radius_m: float, min_similarity: float,
                   same_name_radius_m: float = 0.0, same_name_similarity: float = 0.9) -> np.ndarray:
    """Masker baris OSM yang sudah terwakili di Overture. Butuh kolom x, y (meter), category, name.

    Duplikat bila kategorinya sama dan:
    - jarak <= radius_m dan nama mirip (>= min_similarity) atau salah satu tidak bernama; atau
    - jarak <= same_name_radius_m dan keduanya bernama hampir sama (>= same_name_similarity).
      Ini untuk titik yang sama tapi digambar di posisi berbeda (pintu masuk vs tengah bangunan).
    """
    dup = np.zeros(len(osm), dtype=bool)
    for cat, o_idx in osm.groupby("category").indices.items():
        cand = ov[ov.category == cat]
        if cand.empty:
            continue
        cx, cy, cn = cand.x.to_numpy(), cand.y.to_numpy(), cand.name.to_numpy()
        for i in o_idx:
            row = osm.iloc[i]
            d = np.hypot(cx - row.x, cy - row.y)
            near = np.flatnonzero(d <= radius_m)
            if any(name_similarity(row["name"], cn[j]) >= min_similarity for j in near):
                dup[i] = True
                continue
            if not _norm(row["name"]):
                continue
            far = np.flatnonzero((d > radius_m) & (d <= same_name_radius_m))
            if any(_norm(cn[j]) and name_similarity(row["name"], cn[j]) >= same_name_similarity for j in far):
                dup[i] = True
    return dup


# ---------- pengambilan ----------

def _fetch_overture(cfg: CityConfig, bounds, *, refresh: bool) -> pd.DataFrame:
    cache = cfg.raw_dir / f"overture_places_{cfg.pois['overture_release']}.parquet"
    if not cache.exists() or refresh:
        minx, miny, maxx, maxy = bounds
        src = (f"read_parquet('s3://overturemaps-us-west-2/release/{cfg.pois['overture_release']}"
               f"/theme=places/type=place/*', hive_partitioning=1)")
        log.info("Overture: mengambil tempat dalam bbox %s", [round(b, 3) for b in bounds])
        con = duckdb.connect()
        con.execute("INSTALL httpfs; LOAD httpfs; SET s3_region='us-west-2';")
        cache.parent.mkdir(parents=True, exist_ok=True)
        con.execute(f"""
            COPY (
              SELECT id, names.primary AS name, basic_category, confidence,
                     list_transform(sources, lambda s: s.dataset) AS datasets,
                     bbox.xmin AS lon, bbox.ymin AS lat  -- tempat berupa titik, jadi bbox = koordinatnya
              FROM {src}
              WHERE bbox.xmin BETWEEN {minx} AND {maxx} AND bbox.ymin BETWEEN {miny} AND {maxy}
            ) TO '{cache.as_posix()}' (FORMAT parquet)""")
    return pd.read_parquet(cache)


def _osm_query(cfg: CityConfig) -> str:
    o = cfg.osm
    tags = sorted({(k, v) for cat in cfg.categories.values() for k, v in cat.osm})
    parts = "\n".join(f'  nwr["{k}"="{v}"](area.a);' for k, v in tags)
    return f"""[out:json][timeout:180];
rel["boundary"="administrative"]["name"="{o['city_name']}"]["admin_level"="{o['city_admin_level']}"];
map_to_area->.a;
(
{parts}
);
out center tags;"""


def _osm_frame(cfg: CityConfig, data: dict) -> pd.DataFrame:
    rows = []
    for el in data["elements"]:
        tags = el.get("tags", {})
        cat = classify_osm(tags, cfg)
        if cat is None:
            continue
        if el["type"] == "node":
            lon, lat = el["lon"], el["lat"]
        elif "center" in el:
            lon, lat = el["center"]["lon"], el["center"]["lat"]
        else:
            continue
        raw = next((f"{k}={tags[k]}" for k, _ in (kv for c in cfg.categories.values() for kv in c.osm) if k in tags), None)
        rows.append({"source": "osm", "source_id": f"{el['type']}/{el['id']}", "name": tags.get("name"),
                     "kind": "kategori", "category": cat, "raw_category": raw, "confidence": np.nan,
                     "source_datasets": "OpenStreetMap", "lon": lon, "lat": lat})
    return pd.DataFrame(rows, columns=[c for c in COLUMNS if c != "h3"])


def run(cfg: CityConfig, *, refresh: bool = False) -> dict:
    city = load_city(cfg)
    min_conf = float(cfg.pois["min_confidence"])

    ov_all = _fetch_overture(cfg, city.bounds, refresh=refresh)
    ov_all = ov_all[points_in(city, ov_all.lon.to_numpy(), ov_all.lat.to_numpy())]
    ov = ov_all[ov_all.confidence >= min_conf].copy()
    lookup = overture_lookup(cfg)
    kinds = [classify_overture(b, lookup) for b in ov.basic_category]
    ov = pd.DataFrame({
        "source": "overture", "source_id": ov.id, "name": ov.name,
        "kind": [k for k, _ in kinds], "category": [c for _, c in kinds],
        "raw_category": ov.basic_category, "confidence": ov.confidence,
        "source_datasets": [",".join(sorted({d for d in (ds if ds is not None else []) if d and d != "Overture"}))
                            for ds in ov.datasets],
        "lon": ov.lon, "lat": ov.lat,
    })

    osm_data = fetch.overpass(_osm_query(cfg), cfg.raw_dir / "osm_pois.json", refresh=refresh)
    osm = _osm_frame(cfg, osm_data)
    osm = osm[points_in(city, osm.lon.to_numpy(), osm.lat.to_numpy())].reset_index(drop=True)

    tf = metric_transformer(cfg.roads["metric_crs"])
    for df in (ov, osm):
        df["x"], df["y"] = tf.transform(df.lon.to_numpy(), df.lat.to_numpy())
    ov_cat = ov[ov.kind == "kategori"]
    dup = osm_duplicates(osm, ov_cat, radius_m=float(cfg.pois["dedupe_radius_m"]),
                         min_similarity=float(cfg.pois["dedupe_name_similarity"]),
                         same_name_radius_m=float(cfg.pois.get("dedupe_same_name_radius_m", 0)),
                         same_name_similarity=float(cfg.pois.get("dedupe_same_name_similarity", 0.9)))
    osm_kept = osm[~dup]

    pois = pd.concat([ov, osm_kept], ignore_index=True).drop(columns=["x", "y"])
    pois["h3"] = points_to_cells(pois.lon.to_numpy(), pois.lat.to_numpy(), cfg.h3_res)
    pois = pois[COLUMNS]
    pois.to_parquet(cfg.data_dir / "pois.parquet", index=False)

    per_cat = {}
    for slug in cfg.categories:
        sel = pois[(pois.kind == "kategori") & (pois.category == slug)]
        per_cat[slug] = {"overture": int((sel.source == "overture").sum()), "osm_tambahan": int((sel.source == "osm").sum())}
    stats = {
        "overture_dalam_kota": int(len(ov_all)),
        "overture_lolos_confidence": int(len(ov)),
        "osm_kategori": int(len(osm)),
        "osm_duplikat_dibuang": int(dup.sum()),
        "per_kategori": per_cat,
        "pembangkit": pois[pois.kind == "pembangkit"].groupby("category").size().to_dict(),
        "lainnya": int((pois.kind == "lainnya").sum()),
        "sumber_overture": pd.Series([d for s in ov.source_datasets for d in s.split(",") if d]).value_counts().to_dict(),
    }
    log.info("POI: %s", stats)
    return stats
