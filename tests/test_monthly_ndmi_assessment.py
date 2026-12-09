"""Synthetic fixed-model assessment; no real model, fit or dataset access."""

import numpy as np
import pandas as pd
import pytest

from wildfire_risk_prediction.monthly_ndmi_assessment import assess_fixed_model, compare_predictions


def test_same_rows_and_zero_reference_error_are_handled():
    result = compare_predictions([0.2, 0.2], [0.1, 0.4], [0.2, 0.2])
    assert result["model"]["mae"] == pytest.approx(0.15)
    assert result["baseline"]["mae"] == 0
    assert result["error_reduction_percent"]["mae"] is None


def test_fixed_tree_prediction_once_and_monthly_errors_without_fit():
    class FixedModel:
        calls = 0

        def fit(self, *args, **kwargs):
            raise AssertionError("Assessment must never fit a model")

        def predict(self, data, *, iteration_range):
            self.calls += 1
            assert list(data.columns) == ["vegetation_30d_ndmi"]
            assert iteration_range == (0, 600)
            return np.array([0.2, 0.3, 0.1])

    frame = pd.DataFrame(
        {
            "issue_cutoff_utc": ["2023-01-01", "2023-01-02", "2023-02-01"],
            "vegetation_30d_ndmi": [0.0, 0.0, 0.0],
            "target": [0.1, 0.2, 0.2],
        }
    )
    model = FixedModel()
    _, overall, monthly = assess_fixed_model(model, frame, ["vegetation_30d_ndmi"], "target", 600)
    assert model.calls == 1
    assert [g["rows"] for g in monthly] == [2, 1]
    assert overall["model"]["mae"] == pytest.approx(0.1)
    assert overall["baseline"]["mae"] == pytest.approx(1 / 6)
    assert overall["error_reduction_percent"]["mae"] == pytest.approx(40.0)
    assert sum(g["rows"] * g["model_mae"] for g in monthly) / 3 == pytest.approx(0.1)


def test_bad_prediction_cannot_be_reported_as_completed_metrics():
    with pytest.raises(ValueError):
        compare_predictions([0.1], [np.nan], [0.0])


def test_future_target_cannot_be_given_to_model():
    with pytest.raises(ValueError):
        assess_fixed_model(None, None, ["target"], "target", 600)
