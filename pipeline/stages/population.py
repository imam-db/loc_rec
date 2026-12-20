"""Tahap 2: sebaran populasi per sel H3.

1. Baca jendela raster WorldPop di sekitar kota (disimpan lokal setelah unduhan pertama).
2. Ambil piksel yang pusatnya di dalam batas kota.
3. Kalibrasi tiap piksel ke total penduduk desa/kelurahan (Disdukcapil). Piksel di luar desa
   yang cocok, dan total desa tanpa poligon di OSM, digabung sebagai "wilayah sisa".
4. Jumlahkan per sel H3.

Keluaran: population_hex.parquet (h3, population, worldpop_raw), population_desa.parquet.
"""
from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass

import numpy as np
import pandas as pd
import rasterio
from rasterio.windows import from_bounds

from pipeline import fetch
from pipeline.config import CityConfig
from pipeline.geo import points_in, points_to_cells
from pipeline.stages.boundary import load_admin, load_city

log = logging.getLogger(__name__)

RESIDUAL = ""  # id zona untuk wilayah sisa

_PREFIXES = re.compile(r"^(DESA|KELURAHAN|KEL\.?|DS\.?)\s+")


def normalize_name(name: str) -> str:
    s = re.sub(r"\s+", " ", str(name).strip().upper())
    return _PREFIXES.sub("", s)


@dataclass
class AdminTotals:
    villages: dict[str, int]
    city_total: int
    skipped: list[str]


def parse_admin_totals(records: list[dict], *, name_field: str, value_field: str,
                       district_names: set[str], city_total_row: str) -> AdminTotals:
    """Pisahkan baris desa dari baris kecamatan dan total kota."""
    districts = {normalize_name(d) for d in district_names}
    city_row = normalize_name(city_total_row)
    villages: dict[str, int] = {}
    city_total = None
    skipped = []
    for r in records:
        name = normalize_name(r[name_field])
        value = int(str(r[value_field]).replace(".", "").replace(",", "").strip())
        if name == city_row:
            city_total = value
        elif name in districts:
            skipped.append(name)
        else:
            if name in villages:
                raise ValueError(f"Nama desa ganda di data penduduk: {name}")
            villages[name] = value
    if city_total is None:
        city_total = sum(villages.values())
        log.warning("Baris total kota %r tidak ada; memakai jumlah desa (%s)", city_total_row, city_total)
    elif city_total != sum(villages.values()):
        log.warning("Jumlah desa (%s) berbeda dari total kota (%s)", sum(villages.values()), city_total)
    return AdminTotals(villages, city_total, skipped)


def calibrate(pixel_pop: np.ndarray, pixel_zone: np.ndarray, zone_totals: dict[str, int],
              city_total: int) -> tuple[np.ndarray, pd.DataFrame]:
    """Skala populasi piksel supaya total tiap zona sama dengan data resmi.

    Zona tanpa piksel (desa yang tidak punya poligon) dan piksel tanpa zona
    digabung ke wilayah sisa, yang diskalakan ke `city_total - total zona terpetakan`.
    Bila sebuah zona punya piksel tapi semuanya bernilai 0, totalnya dibagi rata.
    """
    pixel_pop = np.asarray(pixel_pop, dtype=float)
    pixel_zone = np.asarray(pixel_zone, dtype=object)
    out = np.zeros_like(pixel_pop)
    rows = []

    zones_with_pixels = set(pixel_zone[pixel_zone != RESIDUAL])
    mapped_total = 0
    for zone, total in zone_totals.items():
        mask = pixel_zone == zone
        n = int(mask.sum())
        raw = float(pixel_pop[mask].sum())
        if n == 0:
            rows.append({"zona": zone, "total_resmi": total, "piksel": 0, "worldpop": 0.0, "faktor": np.nan,
                         "catatan": "tanpa poligon, masuk wilayah sisa"})
            continue
        mapped_total += total
        if raw > 0:
            factor = total / raw
            out[mask] = pixel_pop[mask] * factor
            note = ""
        else:
            factor = np.nan
            out[mask] = total / n
            note = "WorldPop 0, dibagi rata"
        rows.append({"zona": zone, "total_resmi": total, "piksel": n, "worldpop": raw, "faktor": factor, "catatan": note})

    unknown = zones_with_pixels - set(zone_totals)
    residual_mask = (pixel_zone == RESIDUAL) | np.isin(pixel_zone, list(unknown))
    residual_total = city_total - mapped_total
    raw = float(pixel_pop[residual_mask].sum())
    n = int(residual_mask.sum())
    if residual_total < 0:
        log.warning("Total wilayah sisa negatif (%s), dipotong ke 0", residual_total)
        residual_total = 0
    if n and raw > 0:
        out[residual_mask] = pixel_pop[residual_mask] * (residual_total / raw)
    elif n:
        out[residual_mask] = residual_total / n
    elif residual_total > 0:
        log.warning("Ada %s jiwa di wilayah sisa tapi tidak ada piksel untuk menampungnya", residual_total)
    rows.append({"zona": "(wilayah sisa)", "total_resmi": residual_total, "piksel": n, "worldpop": raw,
                 "faktor": residual_total / raw if raw else np.nan,
                 "catatan": ("zona tak dikenal: " + ", ".join(sorted(unknown))) if unknown else ""})
    return out, pd.DataFrame(rows)


def _read_raster_window(cfg: CityConfig, bounds: tuple[float, float, float, float], *, refresh: bool):
    cache = cfg.raw_dir / "worldpop_window.tif"
    if not cache.exists() or refresh:
        # Server WorldPop tidak mendukung range request, jadi file nasional diunduh utuh,
        # dipotong ke sekitar kota, lalu dihapus. Yang disimpan hanya potongannya.
        full = fetch.download_stream(cfg.population["raster_url"], cfg.raw_dir / "worldpop_full.tif.part")
        try:
            pad = 0.01
            minx, miny, maxx, maxy = bounds
            with rasterio.open(full) as src:
                win = from_bounds(minx - pad, miny - pad, maxx + pad, maxy + pad, src.transform).round_offsets().round_lengths()
                arr = src.read(1, window=win)
                profile = src.profile.copy()
                profile.update(height=arr.shape[0], width=arr.shape[1], transform=src.window_transform(win),
                               driver="GTiff", compress="deflate", tiled=False)
                profile.pop("blockxsize", None)
                profile.pop("blockysize", None)
            with rasterio.open(cache, "w", **profile) as dst:
                dst.write(arr, 1)
        finally:
            full.unlink(missing_ok=True)
    with rasterio.open(cache) as src:
        arr = src.read(1).astype(float)
        if src.nodata is not None:
            arr[arr == src.nodata] = 0.0
        arr[~np.isfinite(arr) | (arr < 0)] = 0.0
        rows, cols = np.indices(arr.shape)
        xs, ys = rasterio.transform.xy(src.transform, rows.ravel(), cols.ravel(), offset="center")
    return arr.ravel(), np.asarray(xs), np.asarray(ys)


def run(cfg: CityConfig, *, refresh: bool = False) -> dict:
    city = load_city(cfg)
    admin = load_admin(cfg)
    villages = admin[admin.level == "desa"]
    districts = set(admin.loc[admin.level == "kecamatan", "name"])

    at = cfg.population["admin_totals"]
    path = fetch.download(at["url"], cfg.raw_dir / "admin_totals.json", refresh=refresh)
    totals = parse_admin_totals(json.loads(path.read_text(encoding="utf-8-sig")), name_field=at["name_field"],
                                value_field=at["value_field"], district_names=districts,
                                city_total_row=at["city_total_row"])

    pop, xs, ys = _read_raster_window(cfg, city.bounds, refresh=refresh)
    inside = points_in(city, xs, ys)
    pop, xs, ys = pop[inside], xs[inside], ys[inside]

    zone = np.full(len(pop), RESIDUAL, dtype=object)
    for _, v in villages.iterrows():
        zone[points_in(v.geometry, xs, ys)] = normalize_name(v["name"])

    calibrated, per_desa = calibrate(pop, zone, totals.villages, totals.city_total)

    cells = points_to_cells(xs, ys, cfg.h3_res)
    hex_df = (pd.DataFrame({"h3": cells, "population": calibrated, "worldpop_raw": pop})
              .groupby("h3", as_index=False).sum())
    hex_df.to_parquet(cfg.data_dir / "population_hex.parquet", index=False)
    per_desa.to_parquet(cfg.data_dir / "population_desa.parquet", index=False)

    osm_names = {normalize_name(n) for n in villages["name"]}
    stats = {
        "total_resmi": totals.city_total,
        "total_terkalibrasi": round(float(hex_df.population.sum())),
        "worldpop_mentah": round(float(pop.sum())),
        "desa_data_resmi": len(totals.villages),
        "desa_tanpa_poligon_osm": sorted(set(totals.villages) - osm_names),
        "desa_osm_tanpa_data": sorted(osm_names - set(totals.villages)),
        "piksel": int(len(pop)),
        "sel_h3": int(len(hex_df)),
    }
    log.info("Populasi: %s", stats)
    return stats
