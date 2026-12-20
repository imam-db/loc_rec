"""Data kota di memori, dimuat dari snapshot pipeline (ADR 0010, spec §5.12).

Satu folder per kota di SNAPSHOT_DIR: city.json, cells.parquet, scores.parquet, pois.parquet.
Semua dimuat sekali saat API mulai, lalu hanya dibaca.
"""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path

import numpy as np
import pandas as pd
import shapely
from fastapi import HTTPException
from shapely.geometry import shape

from pipeline.config import Category
from pipeline.scoring import CategoryScores, CellTable, score_category

log = logging.getLogger(__name__)
EARTH_RADIUS_M = 6_371_008.8


@dataclass
class CitySnapshot:
    slug: str
    name: str
    h3_res: int
    display_res: int
    snapshot_date: str
    config: dict
    stats: dict
    boundary: shapely.Geometry
    cells: pd.DataFrame            # indeks: h3
    scores: pd.DataFrame           # kolom: h3, category, score, label, data_quality, factors
    pois: pd.DataFrame             # POI kategori usaha
    _scores_cache: dict[str, CategoryScores] = field(default_factory=dict, repr=False)

    @classmethod
    def load(cls, folder: Path) -> CitySnapshot:
        meta = json.loads((folder / "city.json").read_text(encoding="utf-8"))
        boundary = shape(meta["boundary"])
        shapely.prepare(boundary)
        cells = pd.read_parquet(folder / "cells.parquet").set_index("h3", drop=False).sort_index()
        return cls(
            slug=meta["slug"], name=meta["name"], h3_res=int(meta["h3_res"]), display_res=int(meta["display_res"]),
            snapshot_date=meta["snapshot_date"], config=meta["config"], stats=meta.get("stats") or {},
            boundary=boundary, cells=cells,
            scores=pd.read_parquet(folder / "scores.parquet"),
            pois=pd.read_parquet(folder / "pois.parquet"),
        )

    # ---------- metadata ----------

    @property
    def scoring(self) -> dict:
        return self.config["scoring"]

    @property
    def bbox(self) -> list[float]:
        return list(self.boundary.bounds)  # [barat, selatan, timur, utara]

    @property
    def center(self) -> list[float]:
        p = self.boundary.representative_point()
        return [p.x, p.y]

    def category(self, slug: str) -> Category:
        c = self.config["categories"].get(slug)
        if c is None:
            raise HTTPException(422, f"Kategori '{slug}' tidak tersedia untuk {self.name}. "
                                     f"Pilihan: {', '.join(self.config['categories'])}")
        return Category(slug=slug, label=c["label"], overture=(), osm=(), data_quality=c["data_quality"],
                        catchment_k=int(c["catchment_k"]), weights=c["weights"], generators=tuple(c["generators"]))

    def contains(self, lat: float, lon: float) -> bool:
        return bool(shapely.intersects_xy(self.boundary, lon, lat))

    # ---------- skor ----------

    @cached_property
    def _scored(self) -> pd.DataFrame:
        """Skor digabung dengan fitur sel, diindeks (kategori, h3)."""
        cols = ["in_city", "desa", "kecamatan", "population"]
        df = self.scores.join(self.cells[cols], on="h3")
        return df.set_index(["category", "h3"], drop=False).sort_index()

    def score_row(self, category: str, cell: str) -> pd.Series | None:
        try:
            return self._scored.loc[(category, cell)]
        except KeyError:
            return None

    def city_scores(self, category: str) -> pd.DataFrame:
        """Skor sel di dalam kota untuk satu kategori, urut skor tertinggi."""
        df = self._scored.xs(category, level="category").reset_index(drop=True)
        df = df[df.in_city]
        return df.sort_values(["score", "population", "h3"], ascending=[False, False, True])

    def competitors(self, category: str, cells: list[str], lat: float, lon: float, limit: int = 10) -> list[dict]:
        p = self.pois[(self.pois.category == category) & self.pois.h3.isin(cells)]
        if p.empty:
            return []
        d = haversine_m(lat, lon, p.lat.to_numpy(), p.lon.to_numpy())
        p = p.assign(jarak_m=np.round(d)).sort_values("jarak_m").head(limit)
        return [
            {"name": None if pd.isna(r.name) else r.name, "source": r.source,
             "raw_category": None if pd.isna(r.raw_category) else r.raw_category,
             "confidence": None if pd.isna(r.confidence) else float(r.confidence),
             "lat": float(r.lat), "lon": float(r.lon), "jarak_m": float(r.jarak_m)}
            for r in p.itertuples(index=False)
        ]

    # ---------- multi-cabang ----------

    @cached_property
    def cell_table(self) -> CellTable:
        c = self.cells

        def col(name: str) -> np.ndarray:
            return c[name].to_numpy(dtype=float) if name in c else np.zeros(len(c))

        return CellTable(
            cells=c.h3.to_numpy(dtype=object),
            in_city=c.in_city.to_numpy(dtype=bool),
            population=col("population"),
            road_score=col("road_score"),
            major_road_m=col("major_road_m"),
            poi_total=col("poi_total"),
            poi_by_category={s: col(f"poi_{s}") for s in self.config["categories"]},
            generators={g: col(f"gen_{g}") for g in self.config["demand_generators"]},
            overture_total=col("overture_total"),
            overture_low_conf=col("overture_low_conf"),
        )

    def category_scores(self, cat: Category) -> CategoryScores:
        if cat.slug not in self._scores_cache:
            self._scores_cache[cat.slug] = score_category(self.cell_table, cat, self.scoring)
        return self._scores_cache[cat.slug]


def haversine_m(lat: float, lon: float, lats: np.ndarray, lons: np.ndarray) -> np.ndarray:
    p1, p2 = np.radians(lat), np.radians(lats)
    dp, dl = p2 - p1, np.radians(lons - lon)
    a = np.sin(dp / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * EARTH_RADIUS_M * np.arcsin(np.sqrt(a))


class Store:
    def __init__(self, cities: dict[str, CitySnapshot]):
        self.cities = cities

    @classmethod
    def load(cls, root: Path) -> Store:
        folders = sorted(p for p in root.iterdir() if (p / "city.json").exists()) if root.exists() else []
        cities = {}
        for f in folders:
            c = CitySnapshot.load(f)
            cities[c.slug] = c
            log.info("Snapshot %s dimuat: %s sel, %s POI", c.slug, len(c.cells), len(c.pois))
        if not cities:
            log.warning("Tidak ada snapshot kota di %s", root)
        return cls(cities)

    def get(self, slug: str) -> CitySnapshot:
        c = self.cities.get(slug)
        if c is None:
            raise HTTPException(404, f"Kota '{slug}' tidak ditemukan")
        return c

    def all(self) -> list[CitySnapshot]:
        return sorted(self.cities.values(), key=lambda c: c.name)
