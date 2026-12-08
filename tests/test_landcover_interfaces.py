import numpy as np
import pytest
from affine import Affine
from pyproj import Transformer
from shapely.geometry import Polygon, box

from wildfire_risk_prediction.landcover_interfaces import (
    GEOD,
    contact_length_m,
    shared_borders,
    unknown_pixel_count,
)

AFFINE = Affine(100, 0, 3_000_000, 0, -100, 4_500_000)
AOI = box(3_000_000, 4_499_800, 3_000_200, 4_500_000)


def test_two_classes_are_separate_and_mercator_is_not_ground_length():
    classes = np.array([[111, 50], [111, 40]])
    to_lonlat = Transformer.from_crs(3857, 4326, always_xy=True).transform
    start, end = to_lonlat(3_000_100, 4_500_000), to_lonlat(3_000_100, 4_499_900)
    expected = GEOD.inv(*start, *end)[2]
    urban = contact_length_m(classes, AFFINE, AOI, 3857, 50)
    agriculture = contact_length_m(classes, AFFINE, AOI, 3857, 40)
    assert urban == pytest.approx(expected, rel=1e-8)
    assert 70 < urban < 90
    assert agriculture == pytest.approx(urban, rel=3e-5)
    assert len(shared_borders(classes, AFFINE, 50)) == 1


def test_four_neighbours_no_diagonal_contact_or_unknown_contact():
    classes = np.array([[111, 0], [-9999, 50]])
    assert contact_length_m(classes, AFFINE, AOI, 3857, 50) == 0
    assert unknown_pixel_count(classes, AFFINE, AOI, -9999) == 2


def test_uniform_forest_has_no_contacts():
    assert len(shared_borders(np.full((2, 2), 111), AFFINE, 50)) == 0
    assert contact_length_m(np.full((2, 2), 20), AFFINE, AOI, 3857, 40) == 0


def test_clipping_and_holes_remove_parts_of_border():
    classes = np.array([[111, 50], [111, 50]])
    full = contact_length_m(classes, AFFINE, AOI, 3857, 50)
    half = box(3_000_000, 4_499_900, 3_000_200, 4_500_000)
    measured = contact_length_m(classes, AFFINE, half, 3857, 50)
    assert measured == pytest.approx(full / 2, rel=2e-5)
    hole = box(3_000_090, 4_499_950, 3_000_110, 4_499_980)
    with_hole = Polygon(AOI.exterior.coords, [hole.exterior.coords])
    assert contact_length_m(classes, AFFINE, with_hole, 3857, 50) < full


def test_aoi_boundary_only_contact_is_excluded():
    classes = np.array([[111, 50], [111, 50]])
    left = box(3_000_000, 4_499_800, 3_000_100, 4_500_000)
    assert contact_length_m(classes, AFFINE, left, 3857, 50) == 0


def test_shrub_counts_and_unclassified_outside_aoi_does_not_count():
    classes = np.array([[20, 50], [-9999, -9999]])
    top = box(3_000_000, 4_499_900, 3_000_200, 4_500_000)
    assert contact_length_m(classes, AFFINE, top, 3857, 50) > 0
    assert unknown_pixel_count(classes, AFFINE, top, -9999) == 0


@pytest.mark.parametrize("crs", [4326, 6933])
def test_unsupported_crs_fails(crs):
    with pytest.raises(ValueError, match="EPSG:3857"):
        contact_length_m(np.array([[111, 50]]), AFFINE, AOI, crs, 50)


def test_rotated_or_wrong_class_request_fails():
    with pytest.raises(ValueError, match="north-up"):
        shared_borders(np.ones((2, 2)), Affine(100, 1, 0, 0, -100, 0), 50)
    with pytest.raises(ValueError, match="agriculture"):
        shared_borders(np.ones((2, 2)), AFFINE, 30)
