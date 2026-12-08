import pytest
from shapely.geometry import LineString, MultiLineString, Point, box

from wildfire_risk_prediction.road_measurements import measure_linework


def test_ground_metres_not_degrees_or_mercator_map_metres():
    result = measure_linework(
        [LineString([(30, 37), (30.001, 37)])], box(29.99, 36.99, 30.01, 37.01)
    )
    assert 88 < result["wgs84_geodesic_m"] < 90
    assert 111 < result["web_mercator_map_m"] < 112
    assert result["longitude_latitude_degrees"] == pytest.approx(0.001)
    assert result["physical_map_accuracy_validated"] is False


def test_multiline_total_equals_sum_of_components():
    a = LineString([(30, 37), (30.001, 37)])
    b = LineString([(30.001, 37), (30.001, 37.001)])
    aoi = box(29.99, 36.99, 30.01, 37.01)
    parts = measure_linework([a, b], aoi)
    combined = measure_linework([MultiLineString([a, b])], aoi)
    assert combined["wgs84_geodesic_m"] == pytest.approx(parts["wgs84_geodesic_m"])


@pytest.mark.parametrize("geometry", [None, Point(30, 37), LineString([(30, 37), (30, 37)])])
def test_invalid_or_non_line_records_rejected(geometry):
    with pytest.raises(ValueError):
        measure_linework([geometry], box(29.99, 36.99, 30.01, 37.01))


def test_line_outside_requested_area_is_not_silently_counted():
    with pytest.raises(ValueError, match="outside"):
        measure_linework([LineString([(30, 37), (31, 37)])], box(29.99, 36.99, 30.01, 37.01))
