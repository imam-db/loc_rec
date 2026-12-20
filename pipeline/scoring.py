"""Model skor lokasi (spec v2 §5.4, §5.5, §5.6, §5.10).

Fungsi murni berbasis numpy, dipakai oleh:
- tahap pipeline `scores` untuk menghitung skor seluruh sel di muka;
- API untuk multi-cabang, yang menghitung ulang skor setelah populasi "terpakai".

Semua array sejajar dengan `CellTable.cells` (satu baris per sel H3).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import h3
import numpy as np

from pipeline.config import FACTORS, Category

# ---------- data sel ----------


@dataclass
class CellTable:
    cells: np.ndarray                 # id sel H3 (str)
    in_city: np.ndarray               # bool: pusat sel di dalam batas kota
    population: np.ndarray            # float
    road_score: np.ndarray            # panjang jalan berbobot di dalam sel
    major_road_m: np.ndarray          # jarak pusat sel ke jalan utama
    poi_total: np.ndarray             # semua POI di dalam sel
    poi_by_category: dict[str, np.ndarray]   # POI kategori usaha per sel
    generators: dict[str, np.ndarray]        # POI pembangkit per kelompok per sel
    overture_total: np.ndarray        # POI Overture per sel (untuk kelengkapan data)
    overture_low_conf: np.ndarray     # POI Overture dengan confidence di bawah ambang "sedang"
    _index: dict[str, int] = field(default_factory=dict, repr=False)

    def __post_init__(self):
        self._index = {c: i for i, c in enumerate(self.cells)}

    def __len__(self) -> int:
        return len(self.cells)

    def index_of(self, cell: str) -> int | None:
        return self._index.get(cell)


def build_rings(cells: np.ndarray, k: int) -> np.ndarray:
    """Matriks indeks tetangga (n_sel × ukuran cincin), -1 untuk tetangga di luar tabel.

    Baris i berisi indeks semua sel dalam `grid_disk(cells[i], k)`, termasuk sel i sendiri.
    """
    index = {c: i for i, c in enumerate(cells)}
    rings = [[index.get(n, -1) for n in h3.grid_disk(c, k)] for c in cells]
    width = max(len(r) for r in rings) if rings else 1
    out = np.full((len(cells), width), -1, dtype=np.int64)
    for i, r in enumerate(rings):
        out[i, : len(r)] = r
    return out


def ring_sum(values: np.ndarray, rings: np.ndarray) -> np.ndarray:
    """Jumlah nilai di cincin tiap sel. Indeks -1 dihitung sebagai 0."""
    padded = np.append(np.asarray(values, dtype=float), 0.0)
    return padded[rings].sum(axis=1)


# ---------- normalisasi ----------


def percentile_rank(values: np.ndarray, reference: np.ndarray) -> np.ndarray:
    """Peringkat persentil 0–1 terhadap distribusi acuan; nilai seri mendapat peringkat tengah."""
    ref = np.sort(np.asarray(reference, dtype=float))
    if len(ref) == 0:
        return np.full(len(values), 0.5)
    v = np.asarray(values, dtype=float)
    below = np.searchsorted(ref, v, side="left")
    upto = np.searchsorted(ref, v, side="right")
    return (below + 0.5 * (upto - below)) / len(ref)


RAW_KEYS = ("populasi", "kompetitor", "kejenuhan", "aktivitas", "pembangkit", "jalan", "jarak_jalan_utama_m")


def raw_factors(t: CellTable, cat: Category, rings: np.ndarray, *, smoothing: float,
                population: np.ndarray | None = None) -> dict[str, np.ndarray]:
    """Nilai mentah faktor di area tangkapan tiap sel. `population` bisa diganti (multi-cabang)."""
    pop = ring_sum(t.population if population is None else population, rings)
    comp = ring_sum(t.poi_by_category.get(cat.slug, np.zeros(len(t))), rings)
    gen = np.zeros(len(t))
    for g in cat.generators:
        gen = gen + t.generators.get(g, 0)
    return {
        "populasi": pop,
        "kompetitor": comp,
        "kejenuhan": comp * 1000.0 / (pop + smoothing),
        "aktivitas": ring_sum(t.poi_total, rings),
        "pembangkit": ring_sum(gen, rings),
        "jalan": ring_sum(t.road_score, rings),
        "jarak_jalan_utama_m": np.asarray(t.major_road_m, dtype=float),
    }


def make_reference(raw: dict[str, np.ndarray], mask: np.ndarray) -> dict[str, np.ndarray]:
    """Distribusi acuan persentil: nilai mentah sel `in_city`."""
    return {k: np.sort(np.asarray(v)[mask]) for k, v in raw.items()}


def normalize(raw: dict[str, np.ndarray], ref: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    """Faktor 0–1, arah "makin tinggi makin baik"."""
    pr = {k: percentile_rank(raw[k], ref[k]) for k in raw}
    jarak = np.nan_to_num(raw["jarak_jalan_utama_m"], nan=np.inf)
    akses_jarak = 1.0 - percentile_rank(jarak, np.nan_to_num(ref["jarak_jalan_utama_m"], nan=np.inf))
    return {
        "populasi": pr["populasi"],
        "kejenuhan": 1.0 - pr["kejenuhan"],
        "aktivitas": pr["aktivitas"],
        "pembangkit": pr["pembangkit"],
        "akses": 0.5 * pr["jalan"] + 0.5 * akses_jarak,
    }


def combine(norm: dict[str, np.ndarray], weights: dict[str, float]) -> np.ndarray:
    """Skor 0–100 (bilangan bulat) dari faktor 0–1 berbobot."""
    total = sum(weights[f] * norm[f] for f in FACTORS)
    return np.clip(np.rint(100.0 * total), 0, 100).astype(int)


def label(score: int, labels: dict) -> str:
    if score < labels["rendah_di_bawah"]:
        return "Rendah"
    return "Tinggi" if score >= labels["tinggi_mulai"] else "Sedang"


def data_quality(t: CellTable, cat: Category, rings: np.ndarray, *, min_pois: int) -> np.ndarray:
    """Kelengkapan data per sel: rendah / sedang / tinggi (spec §5.5)."""
    pois = ring_sum(t.poi_total, rings)
    ov = ring_sum(t.overture_total, rings)
    low = ring_sum(t.overture_low_conf, rings)
    out = np.where(low > 0.5 * np.maximum(ov, 1), "sedang", "tinggi").astype(object)
    out[pois < min_pois] = "rendah"
    if cat.data_quality == "diduga_kurang":
        out[:] = "rendah"
    return out


# ---------- skor satu kategori ----------


@dataclass
class CategoryScores:
    score: np.ndarray
    raw: dict[str, np.ndarray]
    norm: dict[str, np.ndarray]
    quality: np.ndarray
    reference: dict[str, np.ndarray]
    rings: np.ndarray


def score_category(t: CellTable, cat: Category, scoring_cfg: dict) -> CategoryScores:
    rings = build_rings(t.cells, cat.catchment_k)
    raw = raw_factors(t, cat, rings, smoothing=float(scoring_cfg.get("saturation_smoothing", 500)))
    ref = make_reference(raw, t.in_city)
    norm = normalize(raw, ref)
    q = data_quality(t, cat, rings, min_pois=int(scoring_cfg.get("data_quality", {}).get("min_pois", 5)))
    return CategoryScores(combine(norm, cat.weights), raw, norm, q, ref, rings)


def factor_breakdown(cs: CategoryScores, i: int, weights: dict[str, float]) -> list[dict]:
    """Rincian faktor untuk satu sel, siap ditampilkan (F1)."""
    raw_of = {
        "populasi": {"populasi": cs.raw["populasi"][i]},
        "kejenuhan": {"kompetitor": cs.raw["kompetitor"][i], "per_1000_penduduk": cs.raw["kejenuhan"][i]},
        "aktivitas": {"poi": cs.raw["aktivitas"][i]},
        "pembangkit": {"poi": cs.raw["pembangkit"][i]},
        "akses": {"jalan_berbobot_m": cs.raw["jalan"][i], "jarak_jalan_utama_m": cs.raw["jarak_jalan_utama_m"][i]},
    }
    out = []
    for f in FACTORS:
        n = float(cs.norm[f][i])
        out.append({
            "faktor": f,
            "mentah": {k: round(float(v), 2) for k, v in raw_of[f].items()},
            "nilai": round(n, 3),
            "bobot": weights[f],
            "kontribusi": round(100 * weights[f] * n, 1),
        })
    return out


# ---------- multi-cabang (F3) ----------


def greedy_branches(t: CellTable, cat: Category, scoring_cfg: dict, *, n: int, min_distance_km: float,
                    cs: CategoryScores | None = None) -> list[dict]:
    """Pilih hingga n sel cabang secara greedy dengan jarak minimum dan penalti kanibalisasi."""
    cs = cs or score_category(t, cat, scoring_cfg)
    smoothing = float(scoring_cfg.get("saturation_smoothing", 500))
    cannibal = float(scoring_cfg.get("multi_branch", {}).get("cannibalization", 1.0))
    centers = np.array([h3.cell_to_latlng(c) for c in t.cells])
    rings = cs.rings
    pop = np.asarray(t.population, dtype=float).copy()
    candidate = t.in_city.copy()
    chosen: list[dict] = []

    while len(chosen) < n:
        raw = raw_factors(t, cat, rings, smoothing=smoothing, population=pop)
        score = combine(normalize(raw, cs.reference), cat.weights)
        order = np.lexsort((-raw["populasi"], -score))  # skor tertinggi dulu, seri -> populasi terbesar
        pick = next((i for i in order if candidate[i]), None)
        if pick is None:
            break
        nearest_km, overlap = None, 0.0
        if chosen:
            d = [h3.great_circle_distance(tuple(centers[pick]), tuple(centers[c["_i"]]), unit="km") for c in chosen]
            j = int(np.argmin(d))
            nearest_km = round(float(d[j]), 2)
            mine = set(rings[pick][rings[pick] >= 0])
            theirs = set(rings[chosen[j]["_i"]][rings[chosen[j]["_i"]] >= 0])
            overlap = len(mine & theirs) / len(mine)
        chosen.append({
            "_i": int(pick),
            "h3": str(t.cells[pick]),
            "lat": float(centers[pick][0]),
            "lon": float(centers[pick][1]),
            "skor": int(score[pick]),
            "skor_awal": int(cs.score[pick]),
            "populasi_tangkapan": round(float(raw["populasi"][pick])),
            "jarak_cabang_terdekat_km": nearest_km,
            "tumpang_tindih_tangkapan": round(overlap, 2),
        })
        # Populasi di area tangkapan cabang ini dianggap terpakai.
        idx = rings[pick][rings[pick] >= 0]
        pop[idx] *= 1.0 - cannibal
        # Kandidat terlalu dekat dengan cabang ini tidak boleh dipilih.
        d_all = np.array([h3.great_circle_distance(tuple(centers[pick]), tuple(c), unit="km") for c in centers])
        candidate &= d_all >= min_distance_km
        candidate[pick] = False

    for c in chosen:
        c.pop("_i")
    return chosen
