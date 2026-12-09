"""Catch corrupt values and future acquisitions without creating target labels."""

import copy
from datetime import timedelta

import pandas as pd
import pytest

from wildfire_risk_prediction.vegetation_source_integrity import (
    VALUES,
    check_raw_shard,
    check_table,
)


@pytest.fixture
def source():
    cutoff = pd.Timestamp("2020-06-01", tz="UTC")
    areas = {"a": 100.0, "b": 100.0}
    rows = []
    for days in (30, 60):
        for grid in areas:
            rows.append(
                {
                    "grid_id": grid,
                    "window_days": days,
                    "snapshot_cutoff_utc": cutoff.isoformat(),
                    "window_start_utc": (cutoff - timedelta(days=days)).isoformat(),
                    "valid_area_m2": 50.0,
                    "aoi_area_m2": 100.0,
                    "support_to_aoi_ratio": 0.5,
                    "available_at": None,
                    "usage": "retrospective_candidate_only",
                    "processing_version": "landsat_seasonal_window_v1",
                    "ndvi_median_mean": 0.3,
                    "ndmi_median_mean": 0.2,
                    "valid_observation_count_mean": 2.0,
                    "latest_pixel_age_mean_days": 1.0,
                    "median_pixel_age_mean_days": 1.5,
                    "source_acquisition_latest_utc": "2020-05-31T00:00:00+00:00",
                    "source_batch": f"{days}days_batch_000.json",
                }
            )
    spec = {"target": "2020-06-01"}
    raw = {
        "contract": spec,
        "available_at": None,
        "window_days": 30,
        "grid_ids": ["a", "b"],
        "scene_ids": ["scene_a", "scene_b"],
        "scene_acquisition_utc": ["2020-05-30T00:00:00+00:00", "2020-05-31T00:00:00+00:00"],
        "properties": [
            {
                "grid_id": grid,
                "vegetation_support_m2": 50.0,
                "ndvi_m2": 15.0,
                "ndmi_m2": 10.0,
                "observation_count_m2": 100.0,
                "latest_age_days_m2": 50.0,
                "median_age_days_m2": 75.0,
            }
            for grid in areas
        ],
    }
    return pd.DataFrame(rows), cutoff, areas, raw, spec


def test_raw_integrals_and_table_match_without_target_assignment(source):
    frame, cutoff, areas, raw, spec = source
    tables = check_table(frame, cutoff, areas)
    assert check_raw_shard(raw, spec, tables, areas, "30days_batch_000.json") == {
        ("a", 30),
        ("b", 30),
    }
    assert "Y" not in frame and "target" not in frame


@pytest.mark.parametrize("mutation", ["duplicate", "future", "availability", "age", "support"])
def test_table_rejects_existing_contract_violations(source, mutation):
    frame, cutoff, areas, _, _ = source
    frame = frame.copy()
    if mutation == "duplicate":
        frame.loc[1, "grid_id"] = "a"
    elif mutation == "future":
        frame.loc[0, "source_acquisition_latest_utc"] = cutoff.isoformat()
    elif mutation == "availability":
        frame["available_at"] = cutoff.isoformat()
    elif mutation == "age":
        frame.loc[0, "median_pixel_age_mean_days"] = 35.0
    else:
        frame.loc[0, "valid_area_m2"] = 0.0
        frame.loc[0, "support_to_aoi_ratio"] = 0.0
    with pytest.raises(ValueError):
        check_table(frame, cutoff, areas)


@pytest.mark.parametrize("mutation", ["value", "scene", "identity", "missing_integral"])
def test_raw_reconstruction_rejects_tampering(source, mutation):
    frame, cutoff, areas, raw, spec = source
    tables = check_table(frame, cutoff, areas)
    raw = copy.deepcopy(raw)
    if mutation == "value":
        raw["properties"][0]["ndmi_m2"] = 12.0
    elif mutation == "scene":
        raw["scene_acquisition_utc"][0] = cutoff.isoformat()
    elif mutation == "identity":
        raw["grid_ids"][1] = "a"
    else:
        raw["properties"][0]["ndmi_m2"] = None
    with pytest.raises((ValueError, AssertionError)):
        check_raw_shard(raw, spec, tables, areas, "30days_batch_000.json")


@pytest.mark.parametrize("nonzero_integral", [False, True])
def test_empty_observation_stays_missing_and_rejects_stray_integral(source, nonzero_integral):
    frame, cutoff, areas, raw, spec = source
    frame = frame.copy()
    raw = copy.deepcopy(raw)
    empty = frame.window_days.eq(30)
    frame.loc[empty, ["valid_area_m2", "support_to_aoi_ratio"]] = 0
    frame.loc[empty, list(VALUES)] = float("nan")
    frame.loc[empty, "source_acquisition_latest_utc"] = None
    raw["scene_ids"], raw["scene_acquisition_utc"] = [], []
    raw["properties"] = [{"grid_id": grid} for grid in areas]
    tables = check_table(frame, cutoff, areas)
    if nonzero_integral:
        raw["properties"][0]["ndmi_m2"] = 1
        with pytest.raises(ValueError, match="without support"):
            check_raw_shard(raw, spec, tables, areas, "30days_batch_000.json")
    else:
        assert check_raw_shard(raw, spec, tables, areas, "30days_batch_000.json") == {
            ("a", 30),
            ("b", 30),
        }
        assert frame.loc[empty, "ndmi_median_mean"].isna().all()
