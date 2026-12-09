"""Present dated landscape context for one unambiguous atlas cell."""

import math

LANDCOVER_COLUMNS = (
    "forest_fraction",
    "shrub_fraction",
    "agriculture_fraction",
    "urban_fraction",
    "water_fraction",
    "unknown_fraction",
)
PROFILE_COLUMNS = (
    "grid_id",
    "reference_year",
    "covered_area_km2",
    "aoi_area_m2",
    *LANDCOVER_COLUMNS,
    "terrain_support_close_to_aoi",
    "elevation_mean_m",
    "slope_mean_deg",
)


def percentage(fraction):
    # Allow only floating-point boundary noise in the stored fractions.
    if not math.isfinite(fraction) or not -1e-12 <= fraction <= 1 + 1e-12:
        raise ValueError("invalid land cover fraction")
    return min(1, max(0, fraction)) * 100


def landscape_profiles(rows):
    profiles = {}
    for row in rows:
        cell = row["grid_id"]
        if cell in profiles or row["reference_year"] != 2017:
            raise ValueError("unexpected atlas landscape grid or reference year")
        area = row["covered_area_km2"]
        study_area = row["aoi_area_m2"] / 1_000_000
        if (
            not math.isfinite(study_area)
            or not 0 < study_area
            or not 0.99 <= area / study_area <= 1.01
        ):
            raise ValueError("land cover area does not match the study cell")
        fractions = {name: row[name] for name in LANDCOVER_COLUMNS}
        if not 0 <= sum(fractions.values()) <= 1 + 1e-12:
            raise ValueError("invalid combined land cover fractions")
        cover = {
            name.removesuffix("_fraction") + "_pct": percentage(v) for name, v in fractions.items()
        }
        elevation, slope = row["elevation_mean_m"], row["slope_mean_deg"]
        if not (math.isfinite(elevation) and math.isfinite(slope) and 0 <= slope <= 90):
            raise ValueError("invalid atlas terrain values")
        profiles[cell] = {
            "state": "mapped",
            "landcover_year": row["reference_year"],
            "mapped_area_km2": area,
            "landcover": cover,
            "terrain": {"elevation_m": elevation, "slope_deg": slope}
            if row["terrain_support_close_to_aoi"] is True
            else None,
        }
    return profiles


def landscape_for_point(location, profiles):
    if location["state"] != "supported":
        return {"state": location["state"]}
    return profiles.get(location["unique_monthly_cell"], {"state": "unavailable"})
