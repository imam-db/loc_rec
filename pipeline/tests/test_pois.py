import numpy as np
import pandas as pd
import pytest

from pipeline.config import load_config
from pipeline.stages.pois import classify_osm, classify_overture, name_similarity, osm_duplicates, overture_lookup


@pytest.fixture(scope="module")
def cfg():
    return load_config("denpasar")


def test_classify_overture(cfg):
    lookup = overture_lookup(cfg)
    assert classify_overture("coffee_shop", lookup) == ("kategori", "kopi")
    assert classify_overture("laundry_service", lookup) == ("kategori", "laundry")
    assert classify_overture("college_university", lookup) == ("pembangkit", "pendidikan")
    assert classify_overture("hotel", lookup) == ("pembangkit", "penginapan")
    assert classify_overture("bar", lookup) == ("lainnya", None)
    assert classify_overture(None, lookup) == ("lainnya", None)


def test_classify_osm(cfg):
    assert classify_osm({"amenity": "cafe", "name": "X"}, cfg) == "kopi"
    assert classify_osm({"shop": "dry_cleaning"}, cfg) == "laundry"
    assert classify_osm({"shop": "convenience"}, cfg) == "minimarket"
    assert classify_osm({"amenity": "bank"}, cfg) is None


def test_name_similarity():
    assert name_similarity("Kopi Kenangan Renon", "KOPI KENANGAN - Renon") >= 0.9
    assert name_similarity("Indomaret", "Indomaret Sesetan") == 1.0  # salah satu memuat yang lain
    assert name_similarity(None, "Apa saja") == 1.0
    assert name_similarity(float("nan"), "Apa saja") == 1.0  # pandas 3: nama kosong = NaN
    assert name_similarity("Warung Kopi Bali", "Laundry Express") < 0.6


def _frame(rows):
    return pd.DataFrame(rows, columns=["name", "category", "x", "y"])


def test_osm_duplicates():
    ov = _frame([
        ("Kopi Kenangan", "kopi", 0.0, 0.0),
        ("Indomaret Renon", "minimarket", 1000.0, 0.0),
    ])
    osm = _frame([
        ("Kopi Kenangan", "kopi", 10.0, 0.0),          # dekat, nama sama -> duplikat
        ("Kopi Lain Sekali", "kopi", 10.0, 0.0),       # dekat, nama beda -> bukan
        ("Kopi Kenangan", "kopi", 100.0, 0.0),         # nama sama, terlalu jauh -> bukan
        (None, "minimarket", 1020.0, 0.0),             # tanpa nama, dekat, kategori sama -> duplikat
        ("Kopi Kenangan", "laundry", 5.0, 0.0),        # kategori beda -> bukan
    ])
    dup = osm_duplicates(osm, ov, radius_m=30, min_similarity=0.6)
    assert dup.tolist() == [True, False, False, True, False]


def test_osm_duplicates_same_name_wider_radius():
    ov = _frame([("Warung Mak Beng", "rumah_makan", 0.0, 0.0), (None, "kopi", 500.0, 0.0)])
    osm = _frame([
        ("Warung Mak Beng", "rumah_makan", 80.0, 0.0),   # nama sama, 80 m -> duplikat
        ("Warung Mak Beng", "rumah_makan", 150.0, 0.0),  # nama sama, terlalu jauh -> bukan
        ("Warung Bu Made", "rumah_makan", 80.0, 0.0),    # nama lain, 80 m -> bukan
        (None, "rumah_makan", 80.0, 0.0),                # tanpa nama di luar 30 m -> bukan
        ("Kopi X", "kopi", 560.0, 0.0),                  # Overture tanpa nama di 60 m -> bukan
    ])
    dup = osm_duplicates(osm, ov, radius_m=30, min_similarity=0.6, same_name_radius_m=100, same_name_similarity=0.9)
    assert dup.tolist() == [True, False, False, False, False]


def test_osm_duplicates_empty_overture():
    osm = _frame([("A", "kopi", 0.0, 0.0)])
    assert osm_duplicates(osm, _frame([]), radius_m=30, min_similarity=0.6).tolist() == [False]
