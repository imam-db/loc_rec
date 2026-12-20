"""Tahap 6: laporan data (data/<city>/laporan.md) dari statistik tiap tahap."""
from __future__ import annotations

import json
from datetime import date

import pandas as pd

from pipeline.config import CityConfig

LICENSES = {
    "OpenStreetMap": "© kontributor OpenStreetMap, ODbL 1.0",
    "WorldPop": "WorldPop (University of Southampton), CC BY 4.0",
    "Overture": "Overture Maps Foundation. Places: CDLA-Permissive-2.0; tempat bersumber Foursquare: Apache-2.0",
}


def _table(rows: list[dict], cols: list[str]) -> str:
    out = ["| " + " | ".join(cols) + " |", "| " + " | ".join("---" for _ in cols) + " |"]
    for r in rows:
        out.append("| " + " | ".join(str(r.get(c, "")) for c in cols) + " |")
    return "\n".join(out)


def run(cfg: CityConfig, stats: dict) -> dict:
    b, p, poi, r = (stats.get(k, {}) for k in ("boundary", "population", "pois", "roads"))
    lines = [
        f"# Laporan data: {cfg.name}",
        "",
        f"Dibuat otomatis oleh `python -m pipeline run --city {cfg.slug}` pada {date.today().isoformat()}.",
        "Jangan diedit manual; jalankan ulang pipeline.",
        "",
        "## Wilayah",
        f"- Luas kota: {b.get('luas_kota_km2')} km², {b.get('kecamatan')} kecamatan, {b.get('desa')} desa/kelurahan (OSM).",
        f"- Grid: H3 resolusi {cfg.h3_res}, {r.get('sel_h3')} sel menyentuh batas kota.",
        "",
        "## Populasi",
        f"- Total resmi: {p.get('total_resmi'):,} jiwa ({cfg.population['admin_totals']['label']}).".replace(",", "."),
        f"- Total setelah kalibrasi: {p.get('total_terkalibrasi'):,} jiwa; WorldPop mentah: {p.get('worldpop_mentah'):,} jiwa.".replace(",", "."),
        f"- Desa di data resmi tanpa poligon OSM (masuk wilayah sisa): {', '.join(p.get('desa_tanpa_poligon_osm') or ['-'])}.",
        f"- Desa OSM tanpa data resmi: {', '.join(p.get('desa_osm_tanpa_data') or ['-'])}.",
        "",
    ]
    desa_path = cfg.data_dir / "population_desa.parquet"
    if desa_path.exists():
        d = pd.read_parquet(desa_path)
        d["worldpop"] = d.worldpop.round(0).astype(int)
        d["faktor"] = d.faktor.round(2)
        lines += ["<details><summary>Kalibrasi per desa</summary>", "",
                  _table(d.to_dict("records"), ["zona", "total_resmi", "worldpop", "faktor", "piksel", "catatan"]),
                  "", "</details>", ""]

    lines += ["## POI", "",
              f"- Overture di dalam kota: {poi.get('overture_dalam_kota')}; lolos confidence ≥ {cfg.pois['min_confidence']}: {poi.get('overture_lolos_confidence')}.",
              f"- OSM (tag kategori): {poi.get('osm_kategori')}; duplikat Overture dibuang: {poi.get('osm_duplikat_dibuang')}.",
              f"- POI lain untuk faktor aktivitas: {poi.get('lainnya')}.", ""]
    rows = []
    for slug, cat in cfg.categories.items():
        c = (poi.get("per_kategori") or {}).get(slug, {})
        rows.append({"kategori": slug, "overture": c.get("overture"), "osm_tambahan": c.get("osm_tambahan"),
                     "total": (c.get("overture") or 0) + (c.get("osm_tambahan") or 0),
                     "kelengkapan": "**diduga kurang**" if cat.data_quality == "diduga_kurang" else "normal"})
    lines += [_table(rows, ["kategori", "overture", "osm_tambahan", "total", "kelengkapan"]), ""]
    gen = poi.get("pembangkit") or {}
    lines += ["Pembangkit keramaian: " + ", ".join(f"{k} {v}" for k, v in sorted(gen.items())), ""]

    lines += ["## Jalan", "",
              f"- {r.get('ruas_jalan')} ruas ({r.get('ruas_jalan_utama')} jalan utama), total {r.get('panjang_jalan_km')} km.",
              f"- Sel tanpa jalan: {r.get('sel_tanpa_jalan')} dari {r.get('sel_h3')}.", ""]

    src = poi.get("sumber_overture") or {}
    lines += ["## Sumber dan lisensi", "",
              f"- **OpenStreetMap:** {LICENSES['OpenStreetMap']}. Batas wilayah, jalan, POI pelengkap.",
              f"- **Overture Maps** (rilis {cfg.pois['overture_release']}): {LICENSES['Overture']}. "
              f"Sumber data di dalamnya: {', '.join(f'{k} ({v})' for k, v in src.items())}.",
              f"- **{cfg.population['raster_label']}:** {LICENSES['WorldPop']}.",
              f"- **{cfg.population['admin_totals']['label']}:** {cfg.population['admin_totals'].get('license', 'lisensi belum dicatat di konfigurasi')}.", ""]

    path = cfg.data_dir / "laporan.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return {"laporan": str(path.relative_to(cfg.data_dir.parent.parent))}


def load_stats(cfg: CityConfig) -> dict:
    path = cfg.data_dir / "stats.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
