"""Fungsi bantu geometri: relasi OSM ke poligon, sel H3, dan proyeksi metrik."""
from __future__ import annotations

import h3
import numpy as np
from pyproj import Transformer
from shapely import contains_xy
from shapely.geometry import LineString, MultiPolygon, Polygon, mapping, shape
from shapely.ops import polygonize, unary_union


def relation_to_polygon(element: dict) -> Polygon | MultiPolygon:
    """Rakit poligon dari relasi OSM hasil Overpass `out geom` (anggota outer/inner)."""
    outer, inner = [], []
    for m in element.get("members", []):
        if m.get("type") != "way" or "geometry" not in m:
            continue
        line = LineString([(p["lon"], p["lat"]) for p in m["geometry"]])
        (inner if m.get("role") == "inner" else outer).append(line)
    if not outer:
        raise ValueError(f"Relasi {element.get('id')} tidak punya anggota outer")
    shell = unary_union(list(polygonize(unary_union(outer))))
    if inner:
        holes = unary_union(list(polygonize(unary_union(inner))))
        shell = shell.difference(holes)
    if shell.is_empty:
        raise ValueError(f"Relasi {element.get('id')} gagal dirakit menjadi poligon")
    return shell


def cells_covering(geom: Polygon | MultiPolygon, res: int) -> list[str]:
    """Semua sel H3 yang bersinggungan dengan geometri (bukan hanya yang pusatnya di dalam)."""
    shp = h3.geo_to_h3shape(mapping(geom))
    # Untuk MultiPolygon, hasil per bagian digabung dan bisa berisi sel ganda di perbatasan bagian.
    return sorted(set(h3.h3shape_to_cells_experimental(shp, res, contain="overlap")))


def cell_polygon(cell: str) -> Polygon:
    return shape(h3.cells_to_geo([cell]))


def points_to_cells(lon: np.ndarray, lat: np.ndarray, res: int) -> np.ndarray:
    return np.array([h3.latlng_to_cell(y, x, res) for x, y in zip(lon, lat)], dtype=object)


def points_in(geom, lon: np.ndarray, lat: np.ndarray) -> np.ndarray:
    """Masker boolean titik yang berada di dalam geometri."""
    return contains_xy(geom, lon, lat)


def metric_transformer(crs: str) -> Transformer:
    return Transformer.from_crs("EPSG:4326", crs, always_xy=True)
