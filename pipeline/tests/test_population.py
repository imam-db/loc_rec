import logging

import numpy as np
import pytest

from pipeline.stages.population import RESIDUAL, calibrate, normalize_name, parse_admin_totals


def test_normalize_name():
    assert normalize_name("  Dangin  Puri kaja ") == "DANGIN PURI KAJA"
    assert normalize_name("Desa Pemogan") == "PEMOGAN"
    assert normalize_name("Kelurahan Sanur") == "SANUR"


RECORDS = [
    {"WILAYAH": "DENPASAR SELATAN", "JML": "300"},
    {"WILAYAH": "SERANGAN", "JML": "100"},
    {"WILAYAH": "PEDUNGAN", "JML": "200"},
    {"WILAYAH": "DENPASAR UTARA", "JML": "50"},
    {"WILAYAH": "TONJA", "JML": "50"},
    {"WILAYAH": "KOTA DENPASAR", "JML": "350"},
]


def test_parse_admin_totals_separates_villages():
    t = parse_admin_totals(RECORDS, name_field="WILAYAH", value_field="JML",
                           district_names={"Denpasar Selatan", "Denpasar Utara"}, city_total_row="KOTA DENPASAR")
    assert t.villages == {"SERANGAN": 100, "PEDUNGAN": 200, "TONJA": 50}
    assert t.city_total == 350
    assert sorted(t.skipped) == ["DENPASAR SELATAN", "DENPASAR UTARA"]


def test_parse_admin_totals_warns_on_mismatch(caplog):
    recs = RECORDS[:-1] + [{"WILAYAH": "KOTA DENPASAR", "JML": "999"}]
    with caplog.at_level(logging.WARNING):
        t = parse_admin_totals(recs, name_field="WILAYAH", value_field="JML",
                               district_names={"Denpasar Selatan", "Denpasar Utara"}, city_total_row="KOTA DENPASAR")
    assert t.city_total == 999
    assert "berbeda" in caplog.text


def test_parse_admin_totals_rejects_duplicates():
    recs = [{"WILAYAH": "TONJA", "JML": "1"}, {"WILAYAH": "Tonja", "JML": "2"}]
    with pytest.raises(ValueError, match="ganda"):
        parse_admin_totals(recs, name_field="WILAYAH", value_field="JML", district_names=set(), city_total_row="X")


def test_calibrate_matches_zone_totals_and_city_total():
    pop = np.array([1.0, 3.0, 2.0, 2.0, 5.0])
    zone = np.array(["A", "A", "B", "B", RESIDUAL], dtype=object)
    out, table = calibrate(pop, zone, {"A": 40, "B": 10}, city_total=60)
    assert out[zone == "A"].sum() == pytest.approx(40)
    assert out[zone == "B"].sum() == pytest.approx(10)
    assert out[zone == RESIDUAL].sum() == pytest.approx(10)  # 60 - 40 - 10
    assert out.sum() == pytest.approx(60)
    # Proporsi di dalam zona dipertahankan.
    assert out[1] / out[0] == pytest.approx(3.0)


def test_calibrate_zone_without_polygon_goes_to_residual():
    pop = np.array([1.0, 1.0, 4.0])
    zone = np.array(["A", RESIDUAL, RESIDUAL], dtype=object)
    out, table = calibrate(pop, zone, {"A": 10, "SERANGAN": 5}, city_total=25)
    assert out[0] == pytest.approx(10)
    assert out[1:].sum() == pytest.approx(15)  # 5 dari Serangan + 10 sisa
    note = table.set_index("zona").loc["SERANGAN", "catatan"]
    assert "wilayah sisa" in note


def test_calibrate_zero_worldpop_zone_spread_evenly():
    pop = np.array([0.0, 0.0, 0.0, 6.0])
    zone = np.array(["A", "A", "A", RESIDUAL], dtype=object)
    out, _ = calibrate(pop, zone, {"A": 9}, city_total=9)
    assert out[:3].tolist() == pytest.approx([3, 3, 3])
    assert out[3] == pytest.approx(0)


def test_calibrate_unknown_zone_treated_as_residual():
    pop = np.array([2.0, 2.0])
    zone = np.array(["A", "TIDAK_ADA_DI_DATA"], dtype=object)
    out, table = calibrate(pop, zone, {"A": 4}, city_total=10)
    assert out[1] == pytest.approx(6)
    assert "TIDAK_ADA_DI_DATA" in table.iloc[-1]["catatan"]


@pytest.mark.parametrize("seed", range(5))
def test_calibrate_total_always_equals_city_total(seed):
    rng = np.random.default_rng(seed)
    pop = rng.random(200) * 10
    zone = rng.choice(np.array(["A", "B", "C", RESIDUAL], dtype=object), 200)
    totals = {"A": 500, "B": 300, "C": 120, "D": 80}
    out, _ = calibrate(pop, zone, totals, city_total=1200)
    assert out.sum() == pytest.approx(1200)
    assert (out >= 0).all()
