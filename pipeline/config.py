"""Memuat dan memvalidasi konfigurasi kota (config/cities/<slug>.yaml)."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
CONFIG_DIR = REPO_ROOT / "config" / "cities"
DATA_DIR = REPO_ROOT / "data"

DATA_QUALITY_VALUES = {"normal", "diduga_kurang"}
FACTORS = ("populasi", "kejenuhan", "aktivitas", "pembangkit", "akses")


@dataclass(frozen=True)
class Category:
    slug: str
    label: str
    overture: tuple[str, ...]
    osm: tuple[tuple[str, str], ...]  # (key, value)
    data_quality: str
    catchment_k: int
    weights: dict[str, float]
    generators: tuple[str, ...]


@dataclass(frozen=True)
class CityConfig:
    slug: str
    name: str
    osm: dict[str, Any]
    h3_res: int
    h3_display_res: int
    population: dict[str, Any]
    pois: dict[str, Any]
    categories: dict[str, Category]
    demand_generators: dict[str, tuple[str, ...]]
    roads: dict[str, Any]
    scoring: dict[str, Any]
    raw: dict[str, Any] = field(repr=False)

    @property
    def data_dir(self) -> Path:
        return DATA_DIR / self.slug

    @property
    def raw_dir(self) -> Path:
        return self.data_dir / "raw"


class ConfigError(ValueError):
    pass


def _parse_osm_tag(tag: str) -> tuple[str, str]:
    if "=" not in tag:
        raise ConfigError(f"Tag OSM harus berbentuk key=value: {tag!r}")
    key, value = tag.split("=", 1)
    return key.strip(), value.strip()


def parse_config(raw: dict[str, Any]) -> CityConfig:
    for key in ("slug", "name", "osm", "h3", "population", "pois", "categories", "roads"):
        if key not in raw:
            raise ConfigError(f"Konfigurasi tidak punya kunci wajib: {key}")

    generators = {g: tuple(v) for g, v in (raw.get("demand_generators") or {}).items()}
    categories: dict[str, Category] = {}
    seen_overture: dict[str, str] = {}
    for slug, c in raw["categories"].items():
        quality = c.get("data_quality", "normal")
        if quality not in DATA_QUALITY_VALUES:
            raise ConfigError(f"data_quality tidak dikenal untuk {slug}: {quality}")
        overture = tuple(c.get("overture", []))
        for oc in overture:
            if oc in seen_overture:
                raise ConfigError(f"Kategori Overture {oc} dipetakan ke dua kategori: {seen_overture[oc]} dan {slug}")
            seen_overture[oc] = slug
        sc = c.get("scoring") or {}
        weights = {f: float(w) for f, w in (sc.get("weights") or {}).items()}
        if set(weights) != set(FACTORS):
            raise ConfigError(f"Bobot {slug} harus memuat tepat faktor {FACTORS}, bukan {sorted(weights)}")
        if any(w < 0 for w in weights.values()) or abs(sum(weights.values()) - 1) > 1e-6:
            raise ConfigError(f"Bobot {slug} harus non-negatif dan berjumlah 1 (sekarang {sum(weights.values()):.3f})")
        gens = tuple(sc.get("generators", list(generators)))
        unknown = set(gens) - set(generators)
        if unknown:
            raise ConfigError(f"Kelompok pembangkit tidak dikenal untuk {slug}: {sorted(unknown)}")
        k = int(sc.get("catchment_k", 2))
        if not 0 <= k <= 5:
            raise ConfigError(f"catchment_k {slug} harus 0–5")
        categories[slug] = Category(
            slug=slug,
            label=c.get("label", slug),
            overture=overture,
            osm=tuple(_parse_osm_tag(t) for t in c.get("osm", [])),
            data_quality=quality,
            catchment_k=k,
            weights=weights,
            generators=gens,
        )

    for group, values in generators.items():
        clash = set(values) & set(seen_overture)
        if clash:
            raise ConfigError(f"Pembangkit {group} tumpang tindih dengan kategori usaha: {sorted(clash)}")

    return CityConfig(
        slug=raw["slug"],
        name=raw["name"],
        osm=raw["osm"],
        h3_res=int(raw["h3"]["res"]),
        h3_display_res=int(raw["h3"].get("display_res", raw["h3"]["res"] - 1)),
        population=raw["population"],
        pois=raw["pois"],
        categories=categories,
        demand_generators=generators,
        roads=raw["roads"],
        scoring=raw.get("scoring") or {},
        raw=raw,
    )


def load_config(slug: str, config_dir: Path = CONFIG_DIR) -> CityConfig:
    path = config_dir / f"{slug}.yaml"
    if not path.exists():
        available = sorted(p.stem for p in config_dir.glob("*.yaml"))
        raise ConfigError(f"Konfigurasi kota {slug!r} tidak ada. Tersedia: {available}")
    with path.open(encoding="utf-8") as f:
        return parse_config(yaml.safe_load(f))
