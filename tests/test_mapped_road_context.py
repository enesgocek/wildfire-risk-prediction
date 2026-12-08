import geopandas as gpd
import pytest
from pyproj import Geod
from shapely.geometry import GeometryCollection, LineString, MultiPolygon, Point, box

from wildfire_risk_prediction.mapped_road_context import (
    _lineal_part,
    cell_road_context,
    clip_mapped_ways,
    read_mapped_highway_ways,
)


def test_actual_osm_driver_filters_non_road_ways_and_keeps_only_selected_fields(tmp_path):
    path = tmp_path / "sample.osm"
    path.write_text(
        """<osm version="0.6"><node id="1" lat="37" lon="30"/>
    <node id="2" lat="37" lon="30.001"/><node id="3" lat="37.001" lon="30.001"/>
    <way id="11"><nd ref="1"/><nd ref="2"/><tag k="highway" v="track"/>
    <tag k="name" v="synthetic-name-not-selected"/></way>
    <way id="12"><nd ref="2"/><nd ref="3"/><tag k="waterway" v="stream"/></way></osm>""",
        encoding="utf-8",
    )
    roads = read_mapped_highway_ways(path, tmp_path)
    assert list(roads.osm_id) == ["11"]
    assert set(roads.columns) == {"osm_id", "highway", "geometry"}


def test_cell_length_uses_ground_metres_and_zero_is_not_absence():
    line = LineString([(30, 37), (30.001, 37)])
    roads = gpd.GeoDataFrame({"osm_id": ["1"], "highway": ["track"]}, geometry=[line], crs=4326)
    cells = gpd.GeoDataFrame(
        {"grid_id": ["a", "b"]},
        geometry=[box(29.99, 36.99, 30.01, 37.01), box(31, 37, 31.01, 37.01)],
        crs=4326,
    )
    result = cell_road_context(roads, cells, "2018-01-01T21:43:02Z")
    expected = Geod(ellps="WGS84").inv(30, 37, 30.001, 37)[2] / 1000
    assert result.iloc[0].mapped_highway_length_km == pytest.approx(expected)
    assert result.iloc[1].mapped_highway_length_km == 0
    assert not result.road_absence_label_permitted.any()
    assert not result.physical_network_completeness_known.any()


def test_opposite_polygon_orientation_does_not_cancel_support_area():
    polygon_a = box(30, 37, 30.01, 37.01)
    polygon_b = box(30.02, 37, 30.03, 37.01).reverse()
    roads = gpd.GeoDataFrame(
        {"osm_id": ["1"]}, geometry=[LineString([(30, 37.001), (30.001, 37.001)])], crs=4326
    )
    cells = gpd.GeoDataFrame(
        {"grid_id": ["a"]}, geometry=[MultiPolygon([polygon_a, polygon_b])], crs=4326
    )
    result = cell_road_context(roads, cells, "2018-01-01T21:43:02Z")
    assert result.iloc[0].aoi_geodesic_area_km2 > 1.9


def test_duplicate_way_identity_is_not_silently_double_counted():
    roads = gpd.GeoDataFrame(
        {"osm_id": ["1", "1"]}, geometry=[LineString([(30, 37), (30.001, 37)])] * 2, crs=4326
    )
    cells = gpd.GeoDataFrame({"grid_id": ["a"]}, geometry=[box(29, 36, 31, 38)], crs=4326)
    with pytest.raises(ValueError, match="Unique"):
        cell_road_context(roads, cells, "2018-01-01T21:43:02Z")


def test_fast_clip_equals_direct_intersection_and_preserves_inside_geometry():
    domain = box(30, 37, 31, 38)
    geometries = [
        LineString([(30.1, 37.1), (30.2, 37.2)]),
        LineString([(29, 37.5), (32, 37.5)]),
        LineString([(28, 36), (29, 36)]),
    ]
    roads = gpd.GeoDataFrame({"osm_id": ["a", "b", "c"]}, geometry=geometries, crs=4326)
    result, summary = clip_mapped_ways(roads, domain)
    assert set(result.osm_id) == {"a", "b"}
    for row in result.itertuples():
        original = roads.loc[roads.osm_id.eq(row.osm_id)].geometry.iloc[0]
        assert row.geometry.equals(original.intersection(domain))
    assert result.loc[result.osm_id.eq("a")].geometry.iloc[0].wkb == geometries[0].wkb
    assert summary["inside_way_geometry_preserved"] == 1
    assert summary["boundary_ways_intersected"] == 1


def test_lineal_collection_is_preserved_instead_of_dropping_its_line():
    line = LineString([(30, 37), (30.01, 37)])
    collection = GeometryCollection([line, Point(31, 38)])
    assert _lineal_part(collection).equals(line)
    assert _lineal_part(Point(31, 38)) is None
