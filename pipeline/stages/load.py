"""Tahap 7: muat hasil pipeline ke PostGIS (ADR 0008).

Butuh variabel lingkungan DATABASE_URL (mis. postgresql://user:pass@localhost:5432/locintel).
Skema dari api/schema.sql diterapkan dulu, lalu data satu kota diganti utuh dalam satu transaksi.
"""
from __future__ import annotations

import json
import logging
import os
from datetime import date

import geopandas as gpd
import h3
import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
from shapely.geometry import MultiPolygon, Polygon

from pipeline.config import REPO_ROOT, CityConfig
from pipeline.stages.boundary import load_city
from pipeline.stages.population import normalize_name
from pipeline.stages.report import LICENSES, load_stats

log = logging.getLogger(__name__)

SCHEMA = REPO_ROOT / "api" / "schema.sql"


def database_url() -> str:
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise RuntimeError("DATABASE_URL belum di-set (contoh: postgresql://user:pass@localhost:5432/locintel)")
    return url


def _multi(geom) -> MultiPolygon:
    return geom if isinstance(geom, MultiPolygon) else MultiPolygon([geom])


def city_config_json(cfg: CityConfig) -> dict:
    """Bagian konfigurasi yang dibutuhkan API dan frontend."""
    return {
        "categories": {
            s: {"label": c.label, "data_quality": c.data_quality, "catchment_k": c.catchment_k,
                "weights": c.weights, "generators": list(c.generators)}
            for s, c in cfg.categories.items()
        },
        "demand_generators": list(cfg.demand_generators),
        "scoring": cfg.scoring,
        "sources": [
            {"nama": "OpenStreetMap", "lisensi": LICENSES["OpenStreetMap"], "dipakai_untuk": "batas wilayah, jalan, POI pelengkap"},
            {"nama": f"Overture Maps Places (rilis {cfg.pois['overture_release']})", "lisensi": LICENSES["Overture"],
             "dipakai_untuk": "POI usaha dan pembangkit keramaian"},
            {"nama": cfg.population["raster_label"], "lisensi": LICENSES["WorldPop"], "dipakai_untuk": "sebaran populasi"},
            {"nama": cfg.population["admin_totals"]["label"],
             "lisensi": cfg.population["admin_totals"].get("license", ""), "dipakai_untuk": "total penduduk per desa"},
        ],
    }


def run(cfg: CityConfig, *, refresh: bool = False, url: str | None = None) -> dict:
    feat = pd.read_parquet(cfg.data_dir / "hex_features.parquet")
    scores = pd.read_parquet(cfg.data_dir / "hex_scores.parquet")
    pois = pd.read_parquet(cfg.data_dir / "pois.parquet")
    admin = gpd.read_parquet(cfg.data_dir / "admin_areas.parquet")
    desa_pop = pd.read_parquet(cfg.data_dir / "population_desa.parquet").set_index("zona")["total_resmi"]
    city = load_city(cfg)
    stats = load_stats(cfg)

    count_cols = [c for c in feat.columns if c.startswith(("poi_", "gen_", "overture_")) and c != "poi_total"]

    conn = psycopg2.connect(url or database_url())
    try:
        with conn, conn.cursor() as cur:
            cur.execute(SCHEMA.read_text(encoding="utf-8"))
            cur.execute("DELETE FROM cities WHERE slug = %s", (cfg.slug,))  # kaskade ke tabel lain
            cur.execute(
                """INSERT INTO cities (slug, name, boundary, h3_res, display_res, snapshot_date, config, stats)
                   VALUES (%s, %s, ST_GeomFromText(%s, 4326), %s, %s, %s, %s, %s)""",
                (cfg.slug, cfg.name, _multi(city).wkt, cfg.h3_res, cfg.h3_display_res, date.today(),
                 json.dumps(city_config_json(cfg), ensure_ascii=False), json.dumps(stats, ensure_ascii=False)),
            )
            execute_values(cur, """INSERT INTO admin_areas (city_slug, level, name, population, population_source, geom)
                                   VALUES %s""",
                           [(cfg.slug, r.level, r["name"],
                             int(desa_pop[normalize_name(r["name"])]) if r.level == "desa" and normalize_name(r["name"]) in desa_pop else None,
                             cfg.population["admin_totals"]["label"] if r.level == "desa" else None,
                             _multi(r.geometry).wkt) for _, r in admin.iterrows()],
                           template="(%s, %s, %s, %s, %s, ST_GeomFromText(%s, 4326))")
            execute_values(cur, """INSERT INTO pois (city_slug, source, source_id, name, kind, category, raw_category,
                                   confidence, source_datasets, h3, geom) VALUES %s""",
                           [(cfg.slug, r.source, r.source_id, r.name, r.kind, r.category, r.raw_category,
                             None if pd.isna(r.confidence) else float(r.confidence), r.source_datasets, r.h3,
                             float(r.lon), float(r.lat)) for r in pois.itertuples(index=False)],
                           template="(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, ST_SetSRID(ST_MakePoint(%s, %s), 4326))",
                           page_size=2000)
            execute_values(cur, """INSERT INTO hex_features (city_slug, h3, res, in_city, population, poi_total,
                                   road_length_m, road_score, major_road_m, desa, kecamatan, counts, geom) VALUES %s""",
                           [(cfg.slug, r.h3, int(r.res), bool(r.in_city), float(r.population), int(r.poi_total),
                             float(r.road_length_m), float(r.road_score),
                             None if pd.isna(r.major_road_m) else float(r.major_road_m), r.desa, r.kecamatan,
                             json.dumps({c: int(getattr(r, c)) for c in count_cols}),
                             Polygon([(lng, lat) for lat, lng in h3.cell_to_boundary(r.h3)]).wkt)
                            for r in feat.itertuples(index=False)],
                           template="(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, ST_GeomFromText(%s, 4326))",
                           page_size=1000)
            execute_values(cur, """INSERT INTO hex_scores (city_slug, category, h3, score, label, data_quality, factors)
                                   VALUES %s""",
                           [(cfg.slug, r.category, r.h3, int(r.score), r.label, r.data_quality, r.factors)
                            for r in scores.itertuples(index=False)], page_size=2000)
            cur.execute("ANALYZE cities, admin_areas, pois, hex_features, hex_scores")
    finally:
        conn.close()

    out = {"admin_areas": len(admin), "pois": len(pois), "hex_features": len(feat), "hex_scores": len(scores)}
    log.info("Dimuat ke PostGIS: %s", out)
    return out
