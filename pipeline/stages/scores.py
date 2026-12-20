"""Tahap 5: fitur per sel dan skor per (sel, kategori).

Keluaran:
- hex_features.parquet: satu baris per sel (populasi, jumlah POI, jalan, desa, in_city, ...)
- hex_scores.parquet: satu baris per (sel, kategori) dengan skor, label, kelengkapan data, dan rincian faktor
"""
from __future__ import annotations

import json
import logging

import geopandas as gpd
import h3
import numpy as np
import pandas as pd

from pipeline.config import CityConfig
from pipeline.geo import points_in
from pipeline.scoring import CellTable, factor_breakdown, label, score_category
from pipeline.stages.boundary import load_admin, load_city

log = logging.getLogger(__name__)


def build_features(cfg: CityConfig) -> pd.DataFrame:
    """Gabungkan keluaran tahap sebelumnya menjadi satu tabel fitur per sel."""
    roads = pd.read_parquet(cfg.data_dir / "roads_hex.parquet")       # semua sel yang menyentuh kota
    pop = pd.read_parquet(cfg.data_dir / "population_hex.parquet")
    pois = pd.read_parquet(cfg.data_dir / "pois.parquet")

    df = roads.merge(pop[["h3", "population"]], on="h3", how="left").fillna({"population": 0.0})
    extra = sorted(set(pois.h3) - set(df.h3))
    if extra:
        # POI di sel yang pusatnya jauh dari kota tidak mungkin terjadi (POI sudah dipotong batas kota),
        # tapi titik tepat di garis batas bisa jatuh di sel yang tidak ada di grid jalan.
        log.warning("%s sel berisi POI tapi tidak ada di grid; ditambahkan tanpa data jalan", len(extra))
        df = pd.concat([df, pd.DataFrame({"h3": extra, "population": 0.0, "road_length_m": 0.0,
                                          "road_score": 0.0, "major_road_m": np.nan})], ignore_index=True)

    def count(mask, name):
        return pois[mask].groupby("h3").size().rename(name)

    df = df.set_index("h3")
    df = df.join(count(pd.Series(True, index=pois.index), "poi_total"))
    for slug in cfg.categories:
        df = df.join(count((pois.kind == "kategori") & (pois.category == slug), f"poi_{slug}"))
    for g in cfg.demand_generators:
        df = df.join(count((pois.kind == "pembangkit") & (pois.category == g), f"gen_{g}"))
    med = float(cfg.scoring.get("data_quality", {}).get("medium_confidence_below", 0.85))
    df = df.join(count(pois.source == "overture", "overture_total"))
    df = df.join(count((pois.source == "overture") & (pois.confidence < med), "overture_low_conf"))
    count_cols = [c for c in df.columns if c.startswith(("poi_", "gen_", "overture_"))]
    df[count_cols] = df[count_cols].fillna(0).astype(int)
    df = df.reset_index()

    # Pusat sel: di dalam kota? di desa mana?
    latlng = np.array([h3.cell_to_latlng(c) for c in df.h3])
    df["lat"], df["lon"] = latlng[:, 0], latlng[:, 1]
    city = load_city(cfg)
    df["in_city"] = points_in(city, df.lon.to_numpy(), df.lat.to_numpy())
    admin = load_admin(cfg)
    df["desa"] = None
    df["kecamatan"] = None
    for level, col in (("desa", "desa"), ("kecamatan", "kecamatan")):
        for _, a in admin[admin.level == level].iterrows():
            inside = points_in(a.geometry, df.lon.to_numpy(), df.lat.to_numpy())
            df.loc[inside, col] = a["name"]
    df["res"] = cfg.h3_res
    return df.sort_values("h3").reset_index(drop=True)


def cell_table(cfg: CityConfig, feat: pd.DataFrame) -> CellTable:
    return CellTable(
        cells=feat.h3.to_numpy(dtype=object),
        in_city=feat.in_city.to_numpy(dtype=bool),
        population=feat.population.to_numpy(dtype=float),
        road_score=feat.road_score.to_numpy(dtype=float),
        major_road_m=feat.major_road_m.to_numpy(dtype=float),
        poi_total=feat.poi_total.to_numpy(dtype=float),
        poi_by_category={s: feat[f"poi_{s}"].to_numpy(dtype=float) for s in cfg.categories},
        generators={g: feat[f"gen_{g}"].to_numpy(dtype=float) for g in cfg.demand_generators},
        overture_total=feat.overture_total.to_numpy(dtype=float),
        overture_low_conf=feat.overture_low_conf.to_numpy(dtype=float),
    )


def run(cfg: CityConfig, *, refresh: bool = False) -> dict:
    feat = build_features(cfg)
    t = cell_table(cfg, feat)
    labels = cfg.scoring.get("labels", {"rendah_di_bawah": 40, "tinggi_mulai": 70})

    rows = []
    stats: dict = {"sel": len(feat), "sel_in_city": int(feat.in_city.sum()),
                   "sel_tanpa_desa": int(feat.loc[feat.in_city, "desa"].isna().sum()), "kategori": {}}
    for slug, cat in cfg.categories.items():
        cs = score_category(t, cat, cfg.scoring)
        for i, cell in enumerate(t.cells):
            s = int(cs.score[i])
            rows.append({
                "h3": cell, "category": slug, "score": s, "label": label(s, labels),
                "data_quality": cs.quality[i],
                "factors": json.dumps(factor_breakdown(cs, i, cat.weights), ensure_ascii=False),
            })
        sc = cs.score[t.in_city]
        stats["kategori"][slug] = {
            "median": int(np.median(sc)), "p10": int(np.percentile(sc, 10)), "p90": int(np.percentile(sc, 90)),
            "tinggi": int((sc >= labels["tinggi_mulai"]).sum()),
            "kelengkapan": pd.Series(cs.quality[t.in_city]).value_counts().to_dict(),
        }

    feat.to_parquet(cfg.data_dir / "hex_features.parquet", index=False)
    pd.DataFrame(rows).to_parquet(cfg.data_dir / "hex_scores.parquet", index=False)
    log.info("Skor: %s", stats)
    return stats
