"""Tes endpoint API v2 terhadap kota sintetis `uji` (lihat conftest)."""
import time

import h3
from fastapi.testclient import TestClient

from api.main import create_app
from api.ratelimit import RateLimiter
from api.settings import Settings
from api.tests.conftest import CENTER, CITY_CELLS, TEST_URL

LAT, LON = h3.cell_to_latlng(CENTER)


def test_health(client):
    r = client.get("/api/v1/health")
    assert r.status_code == 200 and r.json()["status"] == "ok"


def test_cities_lists_categories(client):
    uji = next(c for c in client.get("/api/v1/cities").json() if c["slug"] == "uji")
    assert {k["slug"] for k in uji["kategori"]} == {"kopi", "minimarket"}
    w, s, e, n = uji["bbox"]
    assert w < LON < e and s < LAT < n
    assert w < uji["pusat"][0] < e and s < uji["pusat"][1] < n


def test_sources(client):
    j = client.get("/api/v1/cities/uji/sources").json()
    assert j["sumber"][0]["lisensi"] == "CC0" and "ringkasan" in j
    assert client.get("/api/v1/cities/tidak-ada/sources").status_code == 404


def test_score_inside_city(client):
    r = client.post("/api/v1/score", json={"city": "uji", "lat": LAT, "lon": LON, "category": "kopi"})
    assert r.status_code == 200
    j = r.json()
    assert j["h3"] == CENTER and 0 <= j["skor"] <= 100
    assert [f["faktor"] for f in j["faktor"]] == ["populasi", "kejenuhan", "aktivitas", "pembangkit", "akses"]
    assert abs(sum(f["kontribusi"] for f in j["faktor"]) - j["skor"]) <= 1
    assert j["area_tangkapan"]["sel"] == 7  # k = 1
    dist = [k["jarak_m"] for k in j["kompetitor_terdekat"]]
    assert dist == sorted(dist) and len(dist) > 0
    assert j["area"]["desa"] == "Desa Uji"


def test_score_flags_undercounted_category(client):
    r = client.post("/api/v1/score", json={"city": "uji", "lat": LAT, "lon": LON, "category": "minimarket"})
    assert r.json()["kelengkapan_data"] == "rendah"


def test_score_outside_city_is_422(client):
    r = client.post("/api/v1/score", json={"city": "uji", "lat": LAT + 0.2, "lon": LON, "category": "kopi"})
    assert r.status_code == 422 and "luar batas" in r.json()["detail"]


def test_score_bad_inputs(client):
    assert client.post("/api/v1/score", json={"city": "uji", "lat": LAT, "lon": LON, "category": "x"}).status_code == 422
    assert client.post("/api/v1/score", json={"city": "x", "lat": LAT, "lon": LON, "category": "kopi"}).status_code == 404
    assert client.post("/api/v1/score", json={"city": "uji", "lat": 120, "lon": LON, "category": "kopi"}).status_code == 422


def test_score_is_fast(client):
    body = {"city": "uji", "lat": LAT, "lon": LON, "category": "kopi"}
    client.post("/api/v1/score", json=body)  # pemanasan koneksi
    t = time.perf_counter()
    for _ in range(10):
        client.post("/api/v1/score", json=body)
    assert (time.perf_counter() - t) / 10 < 0.3


def test_heatmap_res9_only_city_cells(client):
    j = client.get("/api/v1/heatmap", params={"city": "uji", "category": "kopi", "res": 9}).json()
    assert {c["h3"] for c in j["sel"]} == set(CITY_CELLS)


def test_heatmap_res8_averages_children(client):
    j9 = client.get("/api/v1/heatmap", params={"city": "uji", "category": "kopi", "res": 9}).json()["sel"]
    j8 = client.get("/api/v1/heatmap", params={"city": "uji", "category": "kopi"}).json()
    assert j8["res"] == 8
    for parent in j8["sel"]:
        kids = [c["score"] for c in j9 if h3.cell_to_parent(c["h3"], 8) == parent["h3"]]
        assert parent["sel_anak"] == len(kids) and parent["score"] == round(sum(kids) / len(kids))


def test_heatmap_geojson_and_bad_res(client):
    g = client.get("/api/v1/heatmap", params={"city": "uji", "category": "kopi", "format": "geojson"}).json()
    assert g["type"] == "FeatureCollection" and g["features"][0]["geometry"]["type"] in ("Polygon", "MultiPolygon")
    assert client.get("/api/v1/heatmap", params={"city": "uji", "category": "kopi", "res": 10}).status_code == 422


def test_top_areas_sorted_and_not_neighbors(client):
    areas = client.get("/api/v1/top-areas", params={"city": "uji", "category": "kopi", "limit": 5}).json()["area"]
    scores = [a["skor"] for a in areas]
    assert scores == sorted(scores, reverse=True) and len(areas) >= 2
    for i, a in enumerate(areas):
        for b in areas[:i]:
            assert h3.grid_distance(a["h3"], b["h3"]) > 1  # k kategori kopi = 1


def test_multi_branch(client):
    r = client.post("/api/v1/multi-branch", json={"city": "uji", "category": "kopi", "n": 3, "min_distance_km": 0.5})
    j = r.json()
    assert r.status_code == 200 and j["didapat"] == len(j["cabang"]) <= 3
    assert all(b["h3"] in CITY_CELLS for b in j["cabang"])
    far = client.post("/api/v1/multi-branch", json={"city": "uji", "category": "kopi", "n": 5, "min_distance_km": 10}).json()
    assert far["didapat"] == 1 and "kurang dari yang diminta" in far["catatan"]
    assert client.post("/api/v1/multi-branch",
                       json={"city": "uji", "category": "kopi", "n": 6, "min_distance_km": 1}).status_code == 422


def test_rate_limit_returns_429(seeded_db):
    c = TestClient(create_app(Settings(database_url=TEST_URL, rate_limit_per_minute=3)))
    codes = [c.get("/api/v1/cities").status_code for _ in range(4)]
    assert codes == [200, 200, 200, 429]
    assert c.get("/api/v1/health").status_code == 200  # health dikecualikan


def test_rate_limiter_window():
    rl = RateLimiter(2, window_s=60)
    assert rl.hit("a", 0) is None and rl.hit("a", 1) is None
    assert rl.hit("a", 2) == 58
    assert rl.hit("b", 2) is None
    assert rl.hit("a", 60.5) is None  # permintaan pertama sudah keluar jendela
