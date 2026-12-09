"""Synthetic target transforms, leakage guards and training-only baseline controls."""

import numpy as np
import pandas as pd
import pytest

from wildfire_risk_prediction.monthly_ndmi_experiments import (
    feature_subset,
    internal_time_frames,
    learning_target,
    restore_ndmi,
    seasonal_reference,
)


def test_delta_restores_target_without_changing_ndmi_error():
    frame = pd.DataFrame({"target": [0.2, -0.1], "vegetation_30d_ndmi": [0.1, 0.2]})
    delta = learning_target(frame, "target", "delta_from_past_30d_ndmi")
    np.testing.assert_allclose(delta, [0.1, -0.3])
    np.testing.assert_allclose(restore_ndmi(delta, frame, "delta_from_past_30d_ndmi"), frame.target)


def test_seasonal_baseline_does_not_read_evaluation_targets_and_uses_fallback():
    train = pd.DataFrame(
        {
            "grid_id": ["A", "A", "B"],
            "issue_cutoff_utc": ["2018-01-01"] * 3,
            "target": [0.1, 0.3, 0.5],
        }
    )
    evaluation = pd.DataFrame({"grid_id": ["A", "NEW"], "issue_cutoff_utc": ["2022-01-01"] * 2})
    predicted, counts = seasonal_reference(train, evaluation, "target")
    np.testing.assert_allclose(predicted, [0.2, 0.3])
    assert counts["grid_month_fallback_rows"] == 1


def test_internal_split_purges_future_targets_crossing_2021_boundary():
    frame = pd.DataFrame(
        {
            "issue_cutoff_utc": ["2020-10-01", "2020-12-15", "2021-01-15"],
            "future_cutoff_utc": ["2020-11-01", "2021-01-15", "2021-02-15"],
        }
    )
    train, evaluation = internal_time_frames(frame)
    assert train.index.tolist() == [0] and evaluation.index.tolist() == [2]


def test_feature_removal_preserves_order_and_excludes_weather():
    features = [f"weather_{i}" for i in range(11)] + [
        "forest_fraction",
        "vegetation_30d_ndmi",
        "known_endpoint_lead_days",
    ]
    assert feature_subset(features, "without_weather") == features[11:]
    assert feature_subset(features, "vegetation_and_lead_only") == features[-2:]
    with pytest.raises(ValueError):
        feature_subset(features, "unknown")
