"""Tahap 7: tulis snapshot data untuk API ke `snapshots/<kota>/` (ADR 0010, spec §5.12).

Snapshot di-commit ke repo dan dimuat API ke memori. Isinya hanya yang dibutuhkan saat runtime.
"""
from __future__ import annotations

import json
import logging
from datetime import date
from pathlib import Path

import pandas as pd
from shapely.geometry import mapping

from pipeline.config import REPO_ROOT, CityConfig
from pipeline.stages.boundary import load_city
from pipeline.stages.report import LICENSES, load_stats

log = logging.getLogger(__name__)

SNAPSHOT_ROOT = REPO_ROOT / "snapshots"
POI_COLUMNS = ["source", "source_id", "name", "category", "raw_category", "confidence", "lon", "lat", "h3"]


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
            {"nama": "OpenStreetMap", "lisensi": LICENSES["OpenStreetMap"],
             "dipakai_untuk": "batas wilayah, jalan, POI pelengkap"},
            {"nama": f"Overture Maps Places (rilis {cfg.pois['overture_release']})", "lisensi": LICENSES["Overture"],
             "dipakai_untuk": "POI usaha dan pembangkit keramaian"},
            {"nama": cfg.population["raster_label"], "lisensi": LICENSES["WorldPop"], "dipakai_untuk": "sebaran populasi"},
            {"nama": cfg.population["admin_totals"]["label"],
             "lisensi": cfg.population["admin_totals"].get("license", ""), "dipakai_untuk": "total penduduk per desa"},
        ],
    }


def license_text(cfg: CityConfig, meta: dict) -> str:
    sources = "\n".join(f"- **{s['nama']}** ({s['dipakai_untuk']}): {s['lisensi']}" for s in meta["config"]["sources"])
    return f"""# Lisensi snapshot data {cfg.name}

Snapshot ini dibuat oleh pipeline (`python -m pipeline run --city {cfg.slug}`) pada {meta['snapshot_date']}.

Snapshot memuat data turunan OpenStreetMap (jalan, POI pelengkap, batas wilayah), sehingga snapshot
sebagai basis data dirilis di bawah **Open Database License (ODbL) 1.0**:
https://opendatacommons.org/licenses/odbl/1-0/

Sumber data dan lisensinya:

{sources}

Atribusi wajib saat menampilkan atau memakai ulang data ini:
"© kontributor OpenStreetMap, Overture Maps Foundation, WorldPop, {cfg.population['admin_totals']['label']}".
"""


def write_snapshot(out: Path, meta: dict, cells: pd.DataFrame, scores: pd.DataFrame, pois: pd.DataFrame,
                   license_md: str | None = None) -> None:
    """Tulis berkas snapshot. Dipakai juga oleh fixture tes (kota sintetis)."""
    out.mkdir(parents=True, exist_ok=True)
    (out / "city.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    cells.to_parquet(out / "cells.parquet", index=False)
    scores.to_parquet(out / "scores.parquet", index=False)
    pois.to_parquet(out / "pois.parquet", index=False)
    if license_md:
        (out / "LISENSI.md").write_text(license_md, encoding="utf-8")


def run(cfg: CityConfig, *, refresh: bool = False, out_root: Path = SNAPSHOT_ROOT) -> dict:
    cells = pd.read_parquet(cfg.data_dir / "hex_features.parquet")
    scores = pd.read_parquet(cfg.data_dir / "hex_scores.parquet")
    pois = pd.read_parquet(cfg.data_dir / "pois.parquet")
    pois = pois.loc[pois.kind == "kategori", POI_COLUMNS].reset_index(drop=True)

    meta = {
        "slug": cfg.slug,
        "name": cfg.name,
        "h3_res": cfg.h3_res,
        "display_res": cfg.h3_display_res,
        "snapshot_date": date.today().isoformat(),
        "boundary": mapping(load_city(cfg)),
        "config": city_config_json(cfg),
        "stats": load_stats(cfg),
    }
    out = out_root / cfg.slug
    write_snapshot(out, meta, cells, scores, pois, license_text(cfg, meta))
    size_kb = sum(p.stat().st_size for p in out.iterdir()) / 1024
    result = {"folder": str(out.relative_to(REPO_ROOT)), "sel": len(cells), "skor": len(scores),
              "poi_kategori": len(pois), "ukuran_kb": round(size_kb)}
    log.info("Snapshot: %s", result)
    return result
