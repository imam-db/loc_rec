"""Tahap 1: batas kota, kecamatan, dan desa/kelurahan dari OpenStreetMap.

Keluaran:
- boundary.geojson: batas kota
- admin_areas.parquet: GeoParquet kecamatan dan desa (name, level, geometry)
"""
from __future__ import annotations

import json
import logging

import geopandas as gpd
from shapely.geometry import mapping

from pipeline import fetch
from pipeline.config import CityConfig
from pipeline.geo import relation_to_polygon

log = logging.getLogger(__name__)


def _query(cfg: CityConfig) -> str:
    o = cfg.osm
    return f"""[out:json][timeout:180];
rel["boundary"="administrative"]["name"="{o['city_name']}"]["admin_level"="{o['city_admin_level']}"]->.city;
.city map_to_area->.a;
(
  .city;
  rel["boundary"="administrative"]["admin_level"~"^({o['district_admin_level']}|{o['village_admin_level']})$"](area.a);
);
out geom;"""


def run(cfg: CityConfig, *, refresh: bool = False) -> dict:
    data = fetch.overpass(_query(cfg), cfg.raw_dir / "osm_admin.json", refresh=refresh)
    o = cfg.osm
    levels = {
        str(o["city_admin_level"]): "kota",
        str(o["district_admin_level"]): "kecamatan",
        str(o["village_admin_level"]): "desa",
    }

    city_geom = None
    rows = []
    for el in data["elements"]:
        level = levels.get(el["tags"].get("admin_level"))
        if level is None:
            continue
        geom = relation_to_polygon(el)
        if level == "kota":
            if el["tags"].get("name") != o["city_name"]:
                continue
            city_geom = geom
        else:
            rows.append({"osm_id": el["id"], "name": el["tags"]["name"], "level": level, "geometry": geom})

    if city_geom is None:
        raise RuntimeError(f"Batas kota {o['city_name']!r} tidak ditemukan di OSM")

    # Batas OSM bisa sedikit melewati batas kota; potong agar konsisten.
    admin = gpd.GeoDataFrame(rows, crs="EPSG:4326")
    admin["geometry"] = admin.geometry.intersection(city_geom)
    admin = admin[~admin.geometry.is_empty].sort_values(["level", "name"]).reset_index(drop=True)

    cfg.data_dir.mkdir(parents=True, exist_ok=True)
    (cfg.data_dir / "boundary.geojson").write_text(
        json.dumps({"type": "Feature", "properties": {"name": cfg.name}, "geometry": mapping(city_geom)}),
        encoding="utf-8",
    )
    admin.to_parquet(cfg.data_dir / "admin_areas.parquet")

    area_km2 = gpd.GeoSeries([city_geom], crs="EPSG:4326").to_crs(cfg.roads["metric_crs"]).area.iloc[0] / 1e6
    stats = {
        "luas_kota_km2": round(float(area_km2), 1),
        "kecamatan": int((admin.level == "kecamatan").sum()),
        "desa": int((admin.level == "desa").sum()),
    }
    log.info("Batas wilayah: %s", stats)
    return stats


def load_city(cfg: CityConfig):
    from shapely.geometry import shape

    feat = json.loads((cfg.data_dir / "boundary.geojson").read_text(encoding="utf-8"))
    return shape(feat["geometry"])


def load_admin(cfg: CityConfig) -> gpd.GeoDataFrame:
    return gpd.read_parquet(cfg.data_dir / "admin_areas.parquet")
