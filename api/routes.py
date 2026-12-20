"""Endpoint API v2 (spec §5.8, §5.10). Semua hanya baca."""
from __future__ import annotations

import json
from collections import defaultdict
from typing import Literal

import h3
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import Connection, text

from api.cities import category_scores, get_city, inside_city, list_cities
from api.db import get_conn
from pipeline.scoring import greedy_branches, label

router = APIRouter(prefix="/api/v1")


def _polygon(cells) -> dict:
    return h3.cells_to_geo(list(cells))


# ---------- status dan metadata ----------


@router.get("/health")
def health(conn: Connection = Depends(get_conn)):
    n = conn.execute(text("SELECT count(*) FROM cities")).scalar()
    return {"status": "ok", "database": "ok", "kota": n}


@router.get("/cities")
def cities(conn: Connection = Depends(get_conn)):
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
        for c in list_cities(conn)
    ]


@router.get("/cities/{city}/sources")
def sources(city: str, conn: Connection = Depends(get_conn)):
    c = get_city(conn, city)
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
def score(req: ScoreRequest, conn: Connection = Depends(get_conn)):
    city = get_city(conn, req.city)
    cat = city.category(req.category)
    if not inside_city(conn, city.slug, req.lat, req.lon):
        raise HTTPException(422, f"Titik ({req.lat:.5f}, {req.lon:.5f}) berada di luar batas {city.name}. "
                                 "Pilih titik di dalam kota.")
    cell = h3.latlng_to_cell(req.lat, req.lon, city.h3_res)
    row = conn.execute(text("""
        SELECT s.score, s.label, s.data_quality, s.factors, f.desa, f.kecamatan, f.in_city
        FROM hex_scores s JOIN hex_features f USING (city_slug, h3)
        WHERE s.city_slug = :c AND s.category = :k AND s.h3 = :h"""),
        {"c": city.slug, "k": cat.slug, "h": cell}).mappings().first()
    if row is None:
        raise HTTPException(422, "Titik berada di tepi kota yang belum punya data skor.")

    ring = h3.grid_disk(cell, cat.catchment_k)
    competitors = conn.execute(text("""
        SELECT name, source, raw_category, confidence, ST_Y(geom) AS lat, ST_X(geom) AS lon,
               round(ST_Distance(geom::geography, ST_SetSRID(ST_MakePoint(:lon, :lat), 4326)::geography)) AS jarak_m
        FROM pois
        WHERE city_slug = :c AND kind = 'kategori' AND category = :k AND h3 = ANY(:ring)
        ORDER BY jarak_m LIMIT 10"""),
        {"c": city.slug, "k": cat.slug, "ring": list(ring), "lat": req.lat, "lon": req.lon}).mappings().all()
    factors = row["factors"] if isinstance(row["factors"], list) else json.loads(row["factors"])
    return {
        "kota": city.slug,
        "kategori": cat.slug,
        "titik": {"lat": req.lat, "lon": req.lon},
        "h3": cell,
        "skor": row["score"],
        "label": row["label"],
        "kelengkapan_data": row["data_quality"],
        "faktor": factors,
        "area": {"desa": row["desa"], "kecamatan": row["kecamatan"]},
        "kompetitor_terdekat": [dict(r) for r in competitors],
        "area_tangkapan": {"radius_k": cat.catchment_k, "sel": len(ring), "geometri": _polygon(ring)},
        "catatan": "Skor relatif terhadap sel lain di kota yang sama (persentil), bukan prediksi omzet.",
    }


# ---------- F2: heatmap dan area teratas ----------


@router.get("/heatmap")
def heatmap(city: str, category: str, res: int | None = Query(None, ge=5, le=12),
            format: Literal["json", "geojson"] = "json", conn: Connection = Depends(get_conn)):
    c = get_city(conn, city)
    cat = c.category(category)
    res = res or c.display_res
    if res > c.h3_res:
        raise HTTPException(422, f"Resolusi maksimum untuk {c.name} adalah {c.h3_res}")
    rows = conn.execute(text("""
        SELECT s.h3, s.score FROM hex_scores s JOIN hex_features f USING (city_slug, h3)
        WHERE s.city_slug = :c AND s.category = :k AND f.in_city"""), {"c": c.slug, "k": cat.slug}).all()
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
def top_areas(city: str, category: str, limit: int = Query(10, ge=1, le=50), conn: Connection = Depends(get_conn)):
    c = get_city(conn, city)
    cat = c.category(category)
    rows = conn.execute(text("""
        SELECT s.h3, s.score, s.label, s.data_quality, f.desa, f.kecamatan, f.population
        FROM hex_scores s JOIN hex_features f USING (city_slug, h3)
        WHERE s.city_slug = :c AND s.category = :k AND f.in_city
        ORDER BY s.score DESC, f.population DESC, s.h3"""), {"c": c.slug, "k": cat.slug}).mappings().all()
    picked, blocked = [], set()
    for r in rows:
        if r["h3"] in blocked:
            continue
        lat, lon = h3.cell_to_latlng(r["h3"])
        picked.append({"peringkat": len(picked) + 1, "h3": r["h3"], "skor": r["score"], "label": r["label"],
                       "kelengkapan_data": r["data_quality"], "desa": r["desa"], "kecamatan": r["kecamatan"],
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
def multi_branch(req: MultiBranchRequest, conn: Connection = Depends(get_conn)):
    c = get_city(conn, req.city)
    cat = c.category(req.category)
    max_n = int(c.scoring.get("multi_branch", {}).get("max_branches", 10))
    if req.n > max_n:
        raise HTTPException(422, f"Jumlah cabang maksimum {max_n}")
    t, cs = category_scores(conn, c, cat)
    chosen = greedy_branches(t, cat, c.scoring, n=req.n, min_distance_km=req.min_distance_km, cs=cs)
    if chosen:
        names = dict(conn.execute(text("""SELECT h3, coalesce(desa, kecamatan) FROM hex_features
                                         WHERE city_slug = :c AND h3 = ANY(:hs)"""),
                                  {"c": c.slug, "hs": [x["h3"] for x in chosen]}).all())
        for x in chosen:
            x["area"] = names.get(x["h3"])
            x["label"] = label(x["skor"], c.scoring["labels"])
    return {
        "kota": c.slug, "kategori": cat.slug, "diminta": req.n, "didapat": len(chosen),
        "cabang": chosen,
        "catatan": ("Hasil algoritma greedy dengan penalti kanibalisasi; tidak dijamin optimal."
                    + ("" if len(chosen) == req.n else
                       " Jumlah cabang kurang dari yang diminta karena kandidat habis pada jarak minimum ini.")),
    }
