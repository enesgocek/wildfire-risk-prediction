"""Independent measurements of declared WGS84 mapped linear features."""

import math

from pyproj import Geod, Transformer
from shapely.ops import transform


def measure_linework(geometries, aoi):
    if aoi.is_empty or not aoi.is_valid or aoi.geom_type not in {"Polygon", "MultiPolygon"}:
        raise ValueError("Valid polygon AOI required")
    geod = Geod(ellps="WGS84")
    mercator = Transformer.from_crs(4326, 3857, always_xy=True).transform
    totals = {"wgs84_geodesic_m": 0.0, "web_mercator_map_m": 0.0, "longitude_latitude_degrees": 0.0}
    count = 0
    for geometry in geometries:
        if geometry is None or geometry.is_empty or not geometry.is_valid:
            raise ValueError("Missing, empty or invalid geometry")
        if geometry.geom_type not in {"LineString", "MultiLineString"}:
            raise ValueError("Only linework is supported")
        if not aoi.buffer(1e-9).covers(geometry):
            raise ValueError("Line outside requested AOI (1e-9 degree numerical tolerance)")
        values = [
            geod.geometry_length(geometry),
            transform(mercator, geometry).length,
            geometry.length,
        ]
        if any(not math.isfinite(value) or value < 0 for value in values):
            raise ValueError("Invalid measured length")
        for key, value in zip(totals, values, strict=True):
            totals[key] += value
        count += 1
    return {
        "line_record_count": count,
        **totals,
        "aoi_geodesic_area_km2": abs(geod.geometry_area_perimeter(aoi)[0]) / 1e6,
        "physical_map_accuracy_validated": False,
    }
