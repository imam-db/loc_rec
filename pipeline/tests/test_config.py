import copy

import pytest
import yaml

from pipeline.config import CONFIG_DIR, ConfigError, load_config, parse_config


@pytest.fixture
def raw():
    with (CONFIG_DIR / "denpasar.yaml").open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def test_denpasar_config_loads():
    cfg = load_config("denpasar")
    assert cfg.slug == "denpasar"
    assert set(cfg.categories) == {"kopi", "rumah_makan", "minimarket", "laundry"}
    assert cfg.categories["minimarket"].data_quality == "diduga_kurang"
    assert ("amenity", "cafe") in cfg.categories["kopi"].osm
    assert cfg.h3_res == 9


def test_unknown_city_lists_available():
    with pytest.raises(ConfigError, match="denpasar"):
        load_config("kota-yang-tidak-ada")


def test_overture_category_in_two_categories_rejected(raw):
    bad = copy.deepcopy(raw)
    bad["categories"]["laundry"]["overture"].append("cafe")
    with pytest.raises(ConfigError, match="cafe"):
        parse_config(bad)


def test_generator_overlapping_business_category_rejected(raw):
    bad = copy.deepcopy(raw)
    bad["demand_generators"]["kantor"].append("restaurant")
    with pytest.raises(ConfigError, match="restaurant"):
        parse_config(bad)


def test_osm_tag_must_have_equals(raw):
    bad = copy.deepcopy(raw)
    bad["categories"]["kopi"]["osm"] = ["amenity"]
    with pytest.raises(ConfigError, match="key=value"):
        parse_config(bad)


def test_unknown_data_quality_rejected(raw):
    bad = copy.deepcopy(raw)
    bad["categories"]["kopi"]["data_quality"] = "bagus"
    with pytest.raises(ConfigError, match="data_quality"):
        parse_config(bad)
