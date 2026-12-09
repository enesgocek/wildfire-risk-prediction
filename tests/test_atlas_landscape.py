import pytest

from wildfire_risk_prediction.atlas_landscape import landscape_for_point, landscape_profiles


def row(**changes):
    return {
        "grid_id": "land",
        "reference_year": 2017,
        "covered_area_km2": 5.25,
        "aoi_area_m2": 5_250_000,
        "forest_fraction": 0.4,
        "shrub_fraction": 0.25,
        "agriculture_fraction": 0.03,
        "urban_fraction": 0.15,
        "water_fraction": 0.13,
        "unknown_fraction": 0,
        "terrain_support_close_to_aoi": True,
        "elevation_mean_m": 320.0,
        "slope_mean_deg": 12.5,
    } | changes


def test_atlas_landcover_is_dated_and_terrain_uses_its_own_support_flag():
    item = landscape_profiles([row()])["land"]
    assert item["landcover_year"] == 2017
    assert item["landcover"]["forest_pct"] == 40
    assert item["terrain"]["elevation_m"] == 320
    assert landscape_profiles([row(terrain_support_close_to_aoi=False)])["land"]["terrain"] is None


@pytest.mark.parametrize("state", ["outside_supported_area", "multiple_support_cells"])
def test_atlas_landscape_does_not_choose_a_neighbor_or_boundary_cell(state):
    assert landscape_for_point({"state": state}, landscape_profiles([row()])) == {"state": state}


@pytest.mark.parametrize("changes", [{"forest_fraction": 0.7}, {"covered_area_km2": 0.3}])
def test_atlas_rejects_inconsistent_land_area(changes):
    with pytest.raises(ValueError):
        landscape_profiles([row(**changes)])
