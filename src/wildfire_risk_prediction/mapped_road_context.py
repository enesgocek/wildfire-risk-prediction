"""Separate mapped highway-way context; no traffic, ignition or physical absence claims."""

import math

import pandas as pd
import pyogrio
import shapely
from pyproj import Geod
from shapely import STRtree
from shapely.geometry import MultiLineString, box
from shapely.geometry.polygon import orient


def read_mapped_highway_ways(path, temporary_directory):
    previous = {
        name: pyogrio.get_gdal_config_option(name)
        for name in ["CPL_TMPDIR", "OSM_MAX_TMPFILE_SIZE", "OSM_COMPRESS_NODES"]
    }
    pyogrio.set_gdal_config_options(
        {
            "CPL_TMPDIR": str(temporary_directory),
            "OSM_MAX_TMPFILE_SIZE": "128",
            "OSM_COMPRESS_NODES": "YES",
        }
    )
    try:
        # No node-layer spatial filter: reconstruct ways from the complete country
        # first. Only the two selected attributes enter the analysis data frame.
        return pyogrio.read_dataframe(
            path,
            sql="SELECT osm_id, highway FROM lines WHERE highway IS NOT NULL",
            sql_dialect="OGRSQL",
        )
    finally:
        pyogrio.set_gdal_config_options(previous)


def _line_length(geometry, geod):
    if geometry.is_empty:
        return 0.0
    if geometry.geom_type in {"LineString", "LinearRing"}:
        return geod.geometry_length(geometry)
    if geometry.geom_type in {"MultiLineString", "GeometryCollection"}:
        return sum(_line_length(g, geod) for g in geometry.geoms)
    return 0.0  # A point-only contact contributes no line length.


def _area(geometry, geod):
    parts = [geometry] if geometry.geom_type == "Polygon" else geometry.geoms
    return sum(abs(geod.geometry_area_perimeter(orient(part, sign=1))[0]) for part in parts)


def _lineal_part(geometry):
    if geometry.is_empty or geometry.geom_type in {"Point", "MultiPoint"}:
        return None
    if geometry.geom_type in {"LineString", "MultiLineString"}:
        return geometry
    if geometry.geom_type == "GeometryCollection":
        lines = []
        for part in geometry.geoms:
            line = _lineal_part(part)
            if line is not None:
                lines.extend(list(line.geoms) if line.geom_type == "MultiLineString" else [line])
        return MultiLineString(lines) if lines else None
    raise ValueError("Unexpected area geometry in a linear intersection")


def clip_mapped_ways(roads, domain):
    candidates = roads.sindex.query(box(*domain.bounds), predicate="intersects")
    selected = roads.iloc[candidates].copy()
    shapely.prepare(domain)
    selected = selected[shapely.intersects(domain, selected.geometry.values)].copy()
    inside = shapely.covers(domain, selected.geometry.values)
    boundary = selected.index[~inside]
    if len(boundary):
        selected.loc[boundary, "geometry"] = selected.loc[boundary].geometry.intersection(domain)
    collections = selected.geom_type.eq("GeometryCollection")
    selected.geometry = selected.geometry.map(_lineal_part)
    preserved_collections = int((collections & selected.geometry.notna()).sum())
    points_only = int(selected.geometry.isna().sum())
    selected = selected[selected.geometry.notna()].reset_index(drop=True)
    return selected, {
        "boundary_ways_intersected": len(boundary),
        "inside_way_geometry_preserved": int(inside.sum()),
        "lineal_collections_preserved": preserved_collections,
        "point_only_clips_excluded": points_only,
    }


def cell_road_context(roads, cells, snapshot_utc):
    if roads.crs != cells.crs or roads.crs.to_epsg() != 4326:
        raise ValueError("Roads and AOI cells must use WGS84")
    if roads.osm_id.isna().any() or roads.osm_id.duplicated().any():
        raise ValueError("Unique non-null mapped way IDs required")
    if cells.grid_id.duplicated().any() or cells.geometry.is_empty.any():
        raise ValueError("Unique nonempty AOI cells required")
    if not cells.is_valid.all() or not roads.is_valid.all():
        raise ValueError("Valid source geometries required")
    if not roads.geom_type.isin(["LineString", "MultiLineString"]).all():
        raise ValueError("Mapped line geometries required")
    geod = Geod(ellps="WGS84")
    index = STRtree(roads.geometry.values)
    result = []
    for cell in cells.itertuples():
        area_km2 = _area(cell.geometry, geod) / 1e6
        if not math.isfinite(area_km2) or area_km2 <= 0:
            raise ValueError("Positive geodesic AOI support area required")
        candidates = index.query(cell.geometry, predicate="intersects")
        lengths = [
            _line_length(roads.geometry.iloc[i].intersection(cell.geometry), geod)
            for i in candidates
        ]
        length_km = sum(lengths) / 1000
        if not math.isfinite(length_km) or length_km < 0:
            raise ValueError("Invalid mapped-road length")
        result.append(
            {
                "grid_id": cell.grid_id,
                "snapshot_utc": snapshot_utc,
                "aoi_geodesic_area_km2": area_km2,
                "mapped_highway_length_km": length_km,
                "mapped_highway_density_km_per_km2": length_km / area_km2,
                "intersecting_mapped_way_count": sum(length > 0 for length in lengths),
                "physical_network_completeness_known": False,
                "road_absence_label_permitted": False,
            }
        )
    return pd.DataFrame(result)
