"""Mapped class contacts, not a validated WUI or an ignition probability.

Only four-neighbour shared pixel borders count. Lengths are measured on WGS84,
not in distorted Web Mercator map metres. Source classification errors remain.
"""

import numpy as np
import shapely
from affine import Affine
from pyproj import CRS, Geod, Transformer
from shapely.ops import transform

NATURAL_CODES = frozenset([20, *range(111, 117), *range(121, 127)])
ALLOWED_CODES = frozenset([0, 20, 30, 40, 50, 60, 70, 80, 90, 100, 200]) | NATURAL_CODES
GEOD = Geod(ellps="WGS84")


def shared_borders(classes: np.ndarray, affine: Affine, other_code: int):
    """Return native shared borders between forest/shrub and one other class."""
    if classes.ndim != 2 or min(classes.shape) < 1:
        raise ValueError("A nonempty two-dimensional class raster is required")
    if affine.b != 0 or affine.d != 0 or affine.a <= 0 or affine.e >= 0:
        raise ValueError("Only north-up, unrotated positive-width rasters are supported")
    if other_code not in (40, 50):
        raise ValueError("Only agriculture (40) and built-up (50) contacts are supported")
    natural = np.isin(classes, list(NATURAL_CODES))
    other = classes == other_code
    row, col = np.nonzero((natural[:, :-1] & other[:, 1:]) | (other[:, :-1] & natural[:, 1:]))
    x = affine.c + (col + 1) * affine.a
    y = affine.f + row * affine.e
    vertical = np.stack([np.stack([x, y], axis=1), np.stack([x, y + affine.e], axis=1)], axis=1)
    row, col = np.nonzero((natural[:-1, :] & other[1:, :]) | (other[:-1, :] & natural[1:, :]))
    x = affine.c + col * affine.a
    y = affine.f + (row + 1) * affine.e
    horizontal = np.stack([np.stack([x, y], axis=1), np.stack([x + affine.a, y], axis=1)], axis=1)
    return shapely.linestrings(np.concatenate([vertical, horizontal], axis=0))


def contact_length_m(classes, affine, aoi, crs, other_code):
    """Length inside AOI; borders coincident with AOI boundary are excluded.

    Clip before transforming. Densification bounds the straight-line transform
    approximation; 100 m source cells do not imply 100 m classification accuracy.
    """
    if aoi.geom_type not in ("Polygon", "MultiPolygon") or aoi.is_empty or not aoi.is_valid:
        raise ValueError("A valid nonempty polygon AOI is required")
    source_crs = CRS.from_user_input(crs)
    if source_crs.to_epsg() != 3857:
        raise ValueError("This source-specific implementation requires EPSG:3857")
    edges = shared_borders(classes, affine, other_code)
    if len(edges) == 0:
        return 0.0
    clipped = shapely.intersection(edges, aoi)
    clipped = shapely.difference(clipped, aoi.boundary)
    transform_xy = Transformer.from_crs(source_crs, 4326, always_xy=True).transform
    return float(
        sum(
            GEOD.geometry_length(transform(transform_xy, edge.segmentize(25)))
            for edge in clipped
            if not edge.is_empty and edge.length > 0
        )
    )


def unknown_pixel_count(classes, affine, aoi, nodata):
    """Count unknown/nodata pixels with positive-area AOI intersection.

    This is a support check, not a classification-accuracy assessment. A single
    intersecting unknown pixel blocks a measured-zero interpretation.
    """
    unknown = (classes == 0) | ~np.isin(classes, list(ALLOWED_CODES))
    if nodata is not None:
        unknown |= classes == nodata
    row, col = np.nonzero(unknown)
    if len(row) == 0:
        return 0
    x = affine.c + col * affine.a
    y = affine.f + row * affine.e
    pixels = shapely.box(x, y + affine.e, x + affine.a, y)
    return int(np.count_nonzero(shapely.area(shapely.intersection(pixels, aoi)) > 0))
