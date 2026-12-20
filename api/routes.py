"""Endpoint API v2 (spec §5.8, §5.10). Semua hanya baca, dari snapshot di memori (ADR 0010)."""
from __future__ import annotations

import json
from collections import defaultdict
from typing import Literal

import h3
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field

from api.store import Store
from pipeline.scoring import greedy_branches, label

router = APIRouter(prefix="/api/v1")


def get_store(request: Request) -> Store:
    return request.app.state.store


def _polygon(cells) -> dict:
    return h3.cells_to_geo(list(cells))


def _text(v) -> str | None:
    """Teks kosong dari Parquet bisa None atau NaN."""
    return v if isinstance(v, str) and v else None


# ---------- status dan metadata ----------


@router.get("/health")
def health(store: Store = Depends(get_store)):
    return {"status": "ok", "kota": len(store.cities)}


@router.get("/cities")
def cities(store: Store = Depends(get_store)):
    return [
        {
            "slug": c.slug, "nama": c.name, "tanggal_snapshot": c.snapshot_date,
            "h3_res": c.h3_res, "display_res": c.display_res,
            "kategori": [{"slug": s, "label": v["label"], "kelengkapan_data": v["data_quality"],
                          "radius_tangkapan_k": v["catchment_k"], "bobot": v["weights"],
                          "pembangkit": v["generators"]} for s, v in c.config["categories"].items()],
            "label_skor": c.scoring.get("labels"),
            "bbox": [round(v, 5) for v in c.bbox],          # [barat, selatan, timur, utara]
            "pusat": [round(v, 5) for v in c.center],       # [lon, lat]
        }
        for c in store.all()
    ]


@router.get("/cities/{city}/sources")
def sources(city: str, store: Store = Depends(get_store)):
    c = store.get(city)
    st = c.stats or {}
    pois = st.get("pois", {})
    ringkasan = {
        "luas_km2": st.get("boundary", {}).get("luas_kota_km2"),
        "kecamatan": st.get("boundary", {}).get("kecamatan"),
        "desa": st.get("boundary", {}).get("desa"),
        "penduduk": st.get("population", {}).get("total_resmi"),
        "sel_h3": st.get("scores", {}).get("sel_in_city"),
        "poi_dipakai": (pois.get("overture_lolos_confidence", 0) + pois.get("osm_kategori", 0)
                        - pois.get("osm_duplikat_dibuang", 0)) or None,
        "poi_per_kategori": {k: v.get("overture", 0) + v.get("osm_tambahan", 0)
                             for k, v in pois.get("per_kategori", {}).items()},
        "pembangkit": pois.get("pembangkit", {}),
        "panjang_jalan_km": st.get("roads", {}).get("panjang_jalan_km"),
    }
    return {"kota": c.name, "tanggal_snapshot": c.snapshot_date, "sumber": c.config["sources"],
            "ringkasan": ringkasan}


# ---------- F1: analisis titik ----------


class ScoreRequest(BaseModel):
    city: str
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)
    category: str


@router.post("/score")
def score(req: ScoreRequest, store: Store = Depends(get_store)):
    city = store.get(req.city)
    cat = city.category(req.category)
    if not city.contains(req.lat, req.lon):
        raise HTTPException(422, f"Titik ({req.lat:.5f}, {req.lon:.5f}) berada di luar batas {city.name}. "
                                 "Pilih titik di dalam kota.")
    cell = h3.latlng_to_cell(req.lat, req.lon, city.h3_res)
    row = city.score_row(cat.slug, cell)
    if row is None:
        raise HTTPException(422, "Titik berada di tepi kota yang belum punya data skor.")

    ring = h3.grid_disk(cell, cat.catchment_k)
    competitors = city.competitors(cat.slug, list(ring), req.lat, req.lon)
    factors = json.loads(row["factors"])
    return {
        "kota": city.slug,
        "kategori": cat.slug,
        "titik": {"lat": req.lat, "lon": req.lon},
        "h3": cell,
        "skor": int(row["score"]),
        "label": row["label"],
        "kelengkapan_data": row["data_quality"],
        "faktor": factors,
        "area": {"desa": _text(row["desa"]), "kecamatan": _text(row["kecamatan"])},
        "kompetitor_terdekat": competitors,
        "area_tangkapan": {"radius_k": cat.catchment_k, "sel": len(ring), "geometri": _polygon(ring)},
        "catatan": "Skor relatif terhadap sel lain di kota yang sama (persentil), bukan prediksi omzet.",
    }


# ---------- F2: heatmap dan area teratas ----------


@router.get("/heatmap")
def heatmap(city: str, category: str, res: int | None = Query(None, ge=5, le=12),
            format: Literal["json", "geojson"] = "json", store: Store = Depends(get_store)):
    c = store.get(city)
    cat = c.category(category)
    res = res or c.display_res
    if res > c.h3_res:
        raise HTTPException(422, f"Resolusi maksimum untuk {c.name} adalah {c.h3_res}")
    df = c.city_scores(cat.slug).sort_values("h3")
    rows = [(h, int(s)) for h, s in zip(df.h3, df.score)]
    if res == c.h3_res:
        cells = [{"h3": h, "score": s} for h, s in rows]
    else:
        groups: dict[str, list[int]] = defaultdict(list)
        for h, s in rows:
            groups[h3.cell_to_parent(h, res)].append(s)
        cells = [{"h3": p, "score": round(sum(v) / len(v)), "sel_anak": len(v)} for p, v in sorted(groups.items())]
    labels = c.scoring["labels"]
    for x in cells:
        x["label"] = label(x["score"], labels)
    if format == "geojson":
        return {"type": "FeatureCollection", "features": [
            {"type": "Feature", "id": x["h3"], "properties": x, "geometry": _polygon([x["h3"]])} for x in cells]}
    return {"kota": c.slug, "kategori": cat.slug, "res": res, "sel": cells}


@router.get("/top-areas")
def top_areas(city: str, category: str, limit: int = Query(10, ge=1, le=50), store: Store = Depends(get_store)):
    c = store.get(city)
    cat = c.category(category)
    rows = c.city_scores(cat.slug).to_dict("records")
    picked, blocked = [], set()
    for r in rows:
        if r["h3"] in blocked:
            continue
        lat, lon = h3.cell_to_latlng(r["h3"])
        picked.append({"peringkat": len(picked) + 1, "h3": r["h3"], "skor": int(r["score"]), "label": r["label"],
                       "kelengkapan_data": r["data_quality"], "desa": _text(r["desa"]),
                       "kecamatan": _text(r["kecamatan"]),
                       "lat": lat, "lon": lon})
        if len(picked) == limit:
            break
        # Area tangkapan sel terpilih tidak boleh muncul lagi, supaya daftar tidak berisi sel bertetangga.
        blocked.update(h3.grid_disk(r["h3"], cat.catchment_k))
    return {"kota": c.slug, "kategori": cat.slug, "area": picked}


# ---------- F3: multi-cabang ----------


class MultiBranchRequest(BaseModel):
    city: str
    category: str
    n: int = Field(ge=1, le=20)
    min_distance_km: float = Field(1.0, ge=0, le=20)


@router.post("/multi-branch")
def multi_branch(req: MultiBranchRequest, store: Store = Depends(get_store)):
    c = store.get(req.city)
    cat = c.category(req.category)
    max_n = int(c.scoring.get("multi_branch", {}).get("max_branches", 10))
    if req.n > max_n:
        raise HTTPException(422, f"Jumlah cabang maksimum {max_n}")
    chosen = greedy_branches(c.cell_table, cat, c.scoring, n=req.n, min_distance_km=req.min_distance_km,
                             cs=c.category_scores(cat))
    for x in chosen:
        cell = c.cells.loc[x["h3"]]
        x["area"] = _text(cell["desa"]) or _text(cell["kecamatan"])
        x["label"] = label(x["skor"], c.scoring["labels"])
    return {
        "kota": c.slug, "kategori": cat.slug, "diminta": req.n, "didapat": len(chosen),
        "cabang": chosen,
        "catatan": ("Hasil algoritma greedy dengan penalti kanibalisasi; tidak dijamin optimal."
                    + ("" if len(chosen) == req.n else
                       " Jumlah cabang kurang dari yang diminta karena kandidat habis pada jarak minimum ini.")),
    }
