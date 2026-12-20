import h3
import numpy as np
import pytest
from shapely.geometry import box

from pipeline.geo import cells_covering, metric_transformer, relation_to_polygon
from pipeline.stages.roads import segment_lengths, way_cell_lengths

TF = metric_transformer("EPSG:32750")


def _way(coords, role="outer"):
    return {"type": "way", "role": role, "geometry": [{"lon": x, "lat": y} for x, y in coords]}


def test_relation_to_polygon_with_hole_and_split_outer():
    element = {"id": 1, "members": [
        # Batas luar dipecah jadi dua way, seperti yang sering terjadi di OSM.
        _way([(0, 0), (4, 0), (4, 4)]),
        _way([(4, 4), (0, 4), (0, 0)]),
        _way([(1, 1), (2, 1), (2, 2), (1, 2), (1, 1)], role="inner"),
    ]}
    poly = relation_to_polygon(element)
    assert poly.area == pytest.approx(16 - 1)


def test_relation_without_outer_fails():
    with pytest.raises(ValueError, match="outer"):
        relation_to_polygon({"id": 2, "members": []})


def test_cells_covering_includes_edge_cells():
    area = box(115.20, -8.66, 115.22, -8.64)
    cells = cells_covering(area, 9)
    # Setiap titik sudut harus tercakup, termasuk yang pusat selnya di luar kotak.
    for x, y in [(115.20, -8.66), (115.22, -8.64), (115.20, -8.64), (115.22, -8.66)]:
        assert h3.latlng_to_cell(y, x, 9) in cells


def test_segment_lengths_sum_and_max_step():
    xs = np.array([0.0, 100.0, 100.0])
    ys = np.array([0.0, 0.0, 30.0])
    idx, frac, length = segment_lengths(xs, ys, step_m=20)
    assert length.sum() == pytest.approx(130)
    assert length.max() <= 20 + 1e-9
    assert ((frac > 0) & (frac < 1)).all()


def test_way_cell_lengths_total_matches_metric_length():
    lon = np.array([115.200, 115.215, 115.230])
    lat = np.array([-8.650, -8.650, -8.655])
    per_cell = way_cell_lengths(lon, lat, TF, 9)
    xs, ys = TF.transform(lon, lat)
    expected = np.hypot(np.diff(xs), np.diff(ys)).sum()
    assert sum(per_cell.values()) == pytest.approx(expected)
    assert len(per_cell) > 5  # ±3,5 km melewati banyak sel res 9


def test_cells_covering_multipolygon_has_no_duplicates():
    from shapely.geometry import MultiPolygon

    # Dua bagian yang bersebelahan: sel di perbatasan menyentuh keduanya.
    area = MultiPolygon([box(115.20, -8.66, 115.21, -8.64), box(115.21, -8.66, 115.22, -8.64)])
    cells = cells_covering(area, 9)
    assert len(cells) == len(set(cells))
