"""Protect separation of historical inputs and candidate future measurements."""

from datetime import timedelta

import numpy as np
import pandas as pd
import pytest

from wildfire_risk_prediction.monthly_ndmi_components import pair_tables


def source_frame(cutoff, ndmi):
    return pd.DataFrame(
        [
            {
                "grid_id": grid,
                "window_days": days,
                "snapshot_cutoff_utc": cutoff.isoformat(),
                "window_start_utc": (cutoff - timedelta(days=days)).isoformat(),
                "ndvi_median_mean": 0.4,
                "ndmi_median_mean": ndmi,
                "support_to_aoi_ratio": 1.01 if grid == "a" else 0.5,
                "valid_area_m2": 101 if grid == "a" else 50,
                "valid_observation_count_mean": 2,
                "latest_pixel_age_mean_days": 2,
                "median_pixel_age_mean_days": 5,
                "source_acquisition_latest_utc": (cutoff - timedelta(days=1)).isoformat(),
            }
            for days in (30, 60)
            for grid in ("a", "b")
        ]
    )


@pytest.fixture
def pair():
    issue = pd.Timestamp("2020-03-29", tz="UTC")
    endpoint = pd.Timestamp("2020-04-29", tz="UTC")
    return source_frame(issue, 0.1), source_frame(endpoint, 0.2), issue, endpoint


def test_future_outcome_and_quality_never_enter_inputs(pair):
    current, future, issue, endpoint = pair
    x, y = pair_tables(current, future, ["b", "a"], issue, endpoint)
    changed = future.copy()
    changed.ndmi_median_mean = -0.4
    changed.support_to_aoi_ratio = 0.2
    other_x, other_y = pair_tables(current, changed, ["a", "b"], issue, endpoint)
    pd.testing.assert_frame_equal(x, other_x)
    assert not y.candidate_future_30d_ndmi.equals(other_y.candidate_future_30d_ndmi)
    assert x.known_endpoint_lead_days.eq(31).all()
    assert x.vegetation_30d_support_to_aoi_ratio.iloc[0] == 1.01
    assert x.input_support_ratio_above_one_any.iloc[0]
    assert not x.eligible_for_training.any() and not y.eligible_for_training.any()


def test_missing_target_remains_missing_and_does_not_shift_endpoint(pair):
    current, future, issue, endpoint = pair
    future.loc[future.grid_id.eq("b"), "ndmi_median_mean"] = np.nan
    x, y = pair_tables(current, future, ["a", "b"], issue, endpoint)
    assert len(x) == len(y) == 2
    assert pd.isna(y.candidate_future_30d_ndmi.iloc[1])
    assert not y.target_observed.iloc[1]
    assert y.future_cutoff_utc.eq(endpoint.isoformat()).all()


@pytest.mark.parametrize(
    "mutation", ["overlap", "closed_year", "duplicate", "input_future", "target_past"]
)
def test_time_and_key_violations_are_rejected(pair, mutation):
    current, future, issue, endpoint = pair
    if mutation == "overlap":
        endpoint = issue + timedelta(days=14)
    elif mutation == "closed_year":
        endpoint = pd.Timestamp("2024-01-01", tz="UTC")
    elif mutation == "duplicate":
        current = pd.concat([current, current.iloc[:1]])
    elif mutation == "input_future":
        current.loc[0, "source_acquisition_latest_utc"] = issue.isoformat()
    else:
        future.loc[0, "source_acquisition_latest_utc"] = (issue - timedelta(days=1)).isoformat()
    with pytest.raises(ValueError):
        pair_tables(current, future, ["a", "b"], issue, endpoint)
