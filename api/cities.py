"""Akses data kota dari database, dengan cache kecil di memori.

Cache dikunci dengan `loaded_at`, sehingga setelah pipeline memuat ulang data kota,
permintaan berikutnya otomatis memakai data baru.
"""
from __future__ import annotations

import json
from dataclasses import dataclass

import numpy as np
from fastapi import HTTPException
from sqlalchemy import Connection, text

from pipeline.config import Category
from pipeline.scoring import CategoryScores, CellTable, score_category


@dataclass
class CityMeta:
    slug: str
    name: str
    h3_res: int
    display_res: int
    snapshot_date: str
    loaded_at: str
    config: dict
    stats: dict
    bbox: list[float]
    center: list[float]

    def category(self, slug: str) -> Category:
        c = self.config["categories"].get(slug)
        if c is None:
            raise HTTPException(422, f"Kategori '{slug}' tidak tersedia untuk {self.name}. "
                                     f"Pilihan: {', '.join(self.config['categories'])}")
        return Category(slug=slug, label=c["label"], overture=(), osm=(), data_quality=c["data_quality"],
                        catchment_k=int(c["catchment_k"]), weights=c["weights"], generators=tuple(c["generators"]))

    @property
    def scoring(self) -> dict:
        return self.config["scoring"]


_COLUMNS = """slug, name, h3_res, display_res, snapshot_date::text, loaded_at::text, config, stats,
               ARRAY[ST_XMin(boundary), ST_YMin(boundary), ST_XMax(boundary), ST_YMax(boundary)] AS bbox,
               ARRAY[ST_X(ST_PointOnSurface(boundary)), ST_Y(ST_PointOnSurface(boundary))] AS center"""


def get_city(conn: Connection, slug: str) -> CityMeta:
    row = conn.execute(text(f"SELECT {_COLUMNS} FROM cities WHERE slug = :s"), {"s": slug}).mappings().first()
    if row is None:
        raise HTTPException(404, f"Kota '{slug}' tidak ditemukan")
    return CityMeta(**row)


def list_cities(conn: Connection) -> list[CityMeta]:
    rows = conn.execute(text(f"SELECT {_COLUMNS} FROM cities ORDER BY name")).mappings().all()
    return [CityMeta(**r) for r in rows]


def inside_city(conn: Connection, slug: str, lat: float, lon: float) -> bool:
    return bool(conn.execute(
        text("SELECT ST_Intersects(boundary, ST_SetSRID(ST_MakePoint(:lon, :lat), 4326)) FROM cities WHERE slug = :s"),
        {"s": slug, "lat": lat, "lon": lon}).scalar())


# ---------- tabel sel untuk multi-cabang ----------

_tables: dict[tuple[str, str], CellTable] = {}
_scores: dict[tuple[str, str, str], CategoryScores] = {}


def cell_table(conn: Connection, city: CityMeta) -> CellTable:
    key = (city.slug, city.loaded_at)
    if key not in _tables:
        rows = conn.execute(text("""SELECT h3, in_city, population, road_score, major_road_m, poi_total, counts
                                    FROM hex_features WHERE city_slug = :s ORDER BY h3"""),
                            {"s": city.slug}).mappings().all()
        counts = [r["counts"] if isinstance(r["counts"], dict) else json.loads(r["counts"]) for r in rows]

        def col(name):
            return np.array([c.get(name, 0) for c in counts], dtype=float)

        cats = city.config["categories"]
        gens = city.config["demand_generators"]
        _tables.clear()  # satu versi data per proses sudah cukup
        _scores.clear()
        _tables[key] = CellTable(
            cells=np.array([r["h3"] for r in rows], dtype=object),
            in_city=np.array([r["in_city"] for r in rows], dtype=bool),
            population=np.array([r["population"] for r in rows], dtype=float),
            road_score=np.array([r["road_score"] for r in rows], dtype=float),
            major_road_m=np.array([np.nan if r["major_road_m"] is None else r["major_road_m"] for r in rows]),
            poi_total=np.array([r["poi_total"] for r in rows], dtype=float),
            poi_by_category={s: col(f"poi_{s}") for s in cats},
            generators={g: col(f"gen_{g}") for g in gens},
            overture_total=col("overture_total"),
            overture_low_conf=col("overture_low_conf"),
        )
    return _tables[key]


def category_scores(conn: Connection, city: CityMeta, cat: Category) -> tuple[CellTable, CategoryScores]:
    t = cell_table(conn, city)
    key = (city.slug, city.loaded_at, cat.slug)
    if key not in _scores:
        _scores[key] = score_category(t, cat, city.scoring)
    return t, _scores[key]
