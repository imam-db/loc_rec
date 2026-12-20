"""Tes invarian model skor (spec v2 §5.4–5.6, §6)."""
import h3
import numpy as np
import pytest

from pipeline.config import FACTORS, Category
from pipeline.scoring import (
    CellTable, build_rings, combine, data_quality, greedy_branches, label, make_reference, normalize,
    percentile_rank, raw_factors, ring_sum, score_category,
)

CENTER = h3.latlng_to_cell(-8.65, 115.22, 9)
CELLS = np.array(sorted(h3.grid_disk(CENTER, 6)), dtype=object)  # 127 sel
WEIGHTS = {"populasi": 0.25, "kejenuhan": 0.25, "aktivitas": 0.20, "pembangkit": 0.20, "akses": 0.10}
CAT = Category("kopi", "Kopi", (), (), "normal", 2, WEIGHTS, ("kantor",))
CFG = {"saturation_smoothing": 500, "labels": {"rendah_di_bawah": 40, "tinggi_mulai": 70},
       "data_quality": {"min_pois": 5}, "multi_branch": {"cannibalization": 1.0}}


def table(seed: int = 0, **override) -> CellTable:
    rng = np.random.default_rng(seed)
    n = len(CELLS)
    kw = dict(
        cells=CELLS, in_city=np.ones(n, bool),
        population=rng.integers(0, 1500, n).astype(float),
        road_score=rng.uniform(0, 5000, n), major_road_m=rng.uniform(0, 2000, n),
        poi_total=rng.integers(0, 40, n).astype(float),
        poi_by_category={"kopi": rng.integers(0, 4, n).astype(float)},
        generators={"kantor": rng.integers(0, 5, n).astype(float)},
        overture_total=rng.integers(0, 30, n).astype(float),
        overture_low_conf=np.zeros(n),
    )
    kw.update(override)
    return CellTable(**kw)


def fixed_reference_scores(t: CellTable, ref) -> np.ndarray:
    rings = build_rings(t.cells, CAT.catchment_k)
    return combine(normalize(raw_factors(t, CAT, rings, smoothing=500), ref), WEIGHTS)


def reference(t: CellTable):
    rings = build_rings(t.cells, CAT.catchment_k)
    return make_reference(raw_factors(t, CAT, rings, smoothing=500), t.in_city)


# ---------- dasar ----------


def test_build_rings_includes_self_and_marks_missing_neighbors():
    rings = build_rings(CELLS, 2)
    i = list(CELLS).index(CENTER)
    assert rings.shape == (len(CELLS), 19)
    assert i in rings[i] and (rings[i] >= 0).all()  # sel tengah: semua tetangga ada
    edge = list(CELLS).index(sorted(h3.grid_ring(CENTER, 6))[0])
    assert (rings[edge] == -1).any()  # sel tepi: sebagian tetangga di luar tabel


def test_ring_sum_ignores_missing_neighbors():
    rings = np.array([[0, 1, -1], [1, -1, -1]])
    assert ring_sum(np.array([2.0, 3.0]), rings).tolist() == [5.0, 3.0]


def test_percentile_rank_bounds_and_ties():
    ref = np.array([1, 2, 2, 3])
    assert percentile_rank(np.array([0, 2, 9]), ref).tolist() == [0.0, 0.5, 1.0]


def test_label_thresholds():
    labels = CFG["labels"]
    assert [label(s, labels) for s in (0, 39, 40, 69, 70, 100)] == \
        ["Rendah", "Rendah", "Sedang", "Sedang", "Tinggi", "Tinggi"]


# ---------- invarian ----------


@pytest.mark.parametrize("seed", range(5))
def test_scores_within_0_100(seed):
    cs = score_category(table(seed), CAT, CFG)
    assert cs.score.min() >= 0 and cs.score.max() <= 100
    for f in FACTORS:
        assert ((cs.norm[f] >= 0) & (cs.norm[f] <= 1)).all()


def test_extreme_weights_give_full_range():
    one_hot = {f: 1.0 if f == "populasi" else 0.0 for f in FACTORS}
    cat = Category("x", "x", (), (), "normal", 0, one_hot, ())
    t = table(1, population=np.arange(len(CELLS), dtype=float))
    s = score_category(t, cat, CFG).score
    assert s.max() == 100 and s.min() == 0


@pytest.mark.parametrize("seed", range(5))
def test_more_competitors_never_raises_score(seed):
    """Menambah kompetitor (jumlah POI total tetap) tidak pernah menaikkan skor sel mana pun."""
    t = table(seed)
    ref = reference(t)
    before = fixed_reference_scores(t, ref)
    rng = np.random.default_rng(100 + seed)
    comp = t.poi_by_category["kopi"].copy()
    comp[rng.integers(0, len(CELLS), 10)] += 3
    after = fixed_reference_scores(table(seed, poi_by_category={"kopi": comp}), ref)
    assert (after <= before).all()
    assert (after < before).any()


@pytest.mark.parametrize("seed", range(5))
def test_more_population_never_lowers_score(seed):
    t = table(seed)
    ref = reference(t)
    before = fixed_reference_scores(t, ref)
    pop = t.population.copy()
    pop[np.random.default_rng(200 + seed).integers(0, len(CELLS), 10)] += 800
    after = fixed_reference_scores(table(seed, population=pop), ref)
    assert (after >= before).all()
    assert (after > before).any()


def test_more_competitors_lowers_own_rank_even_with_recomputed_reference():
    t = table(3)
    i = list(CELLS).index(CENTER)
    before = score_category(t, CAT, CFG).score[i]
    comp = t.poi_by_category["kopi"].copy()
    comp[i] += 20
    after = score_category(table(3, poi_by_category={"kopi": comp}), CAT, CFG).score[i]
    assert after < before


def test_cells_outside_city_do_not_shift_distribution():
    """Nilai sel di luar kota tidak masuk semesta persentil (jarak jalan utama hanya milik sel itu sendiri)."""
    t = table(4)
    in_city = t.in_city.copy()
    edge = [list(CELLS).index(c) for c in h3.grid_ring(CENTER, 6)]
    in_city[edge] = False
    base = score_category(table(4, in_city=in_city), CAT, CFG).score
    far = t.major_road_m.copy()
    far[edge] = 1e5
    changed = score_category(table(4, in_city=in_city, major_road_m=far), CAT, CFG).score
    assert (changed[in_city] == base[in_city]).all()
    assert (changed[~in_city] <= base[~in_city]).all()


# ---------- kelengkapan data ----------


def test_data_quality_rules():
    n = len(CELLS)
    rings = build_rings(CELLS, 0)
    t = table(0, poi_total=np.r_[np.full(n - 2, 10.0), 2.0, 10.0],
              overture_total=np.full(n, 10.0), overture_low_conf=np.r_[np.zeros(n - 1), 8.0])
    q = data_quality(t, CAT, rings, min_pois=5)
    assert q[0] == "tinggi" and q[n - 2] == "rendah" and q[n - 1] == "sedang"
    flagged = Category("m", "m", (), (), "diduga_kurang", 0, WEIGHTS, ())
    assert set(data_quality(t, flagged, rings, min_pois=5)) == {"rendah"}


# ---------- multi-cabang ----------


def test_greedy_respects_min_distance_and_count():
    t = table(5)
    out = greedy_branches(t, CAT, CFG, n=4, min_distance_km=0.8)
    assert len(out) == 4
    pts = [(b["lat"], b["lon"]) for b in out]
    for i in range(len(pts)):
        for j in range(i):
            assert h3.great_circle_distance(pts[i], pts[j], unit="km") >= 0.8
    assert out[0]["skor"] == max(score_category(t, CAT, CFG).score[t.in_city])


def test_greedy_reports_fewer_when_candidates_run_out():
    out = greedy_branches(table(6), CAT, CFG, n=10, min_distance_km=5)
    assert len(out) == 1


def test_cannibalization_pushes_next_branch_away():
    """Populasi terpusat di satu titik: tanpa penalti cabang kedua menempel cabang pertama."""
    n = len(CELLS)
    dense = np.isin(CELLS, list(h3.grid_disk(CENTER, 2)))
    t = table(7, population=np.where(dense, 1500.0, 50.0), poi_total=np.full(n, 10.0),
              poi_by_category={"kopi": np.zeros(n)}, generators={"kantor": np.zeros(n)},
              road_score=np.full(n, 100.0), major_road_m=np.full(n, 100.0))
    with_penalty = greedy_branches(t, CAT, CFG, n=2, min_distance_km=0.2)
    no_penalty = greedy_branches(t, CAT, {**CFG, "multi_branch": {"cannibalization": 0.0}}, n=2, min_distance_km=0.2)
    assert all(b["skor"] == b["skor_awal"] for b in no_penalty)
    assert with_penalty[0]["h3"] == no_penalty[0]["h3"]
    assert with_penalty[1]["tumpang_tindih_tangkapan"] < no_penalty[1]["tumpang_tindih_tangkapan"]
    assert with_penalty[1]["populasi_tangkapan"] < no_penalty[1]["populasi_tangkapan"]
