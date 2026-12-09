"""Synthetic input guards only; no model fit or real-data scoring."""

import numpy as np
import pandas as pd
import pytest

from wildfire_risk_prediction.monthly_ndmi_training import regression_errors, validate_role_frame

FEATURES = [f"past_{i}" for i in range(28)]


def frame():
    data = pd.DataFrame(np.zeros((2, 28)), columns=FEATURES)
    return data.assign(
        grid_id=["A", "B"],
        issue_cutoff_utc=["2022-01-01"] * 2,
        role="tuning",
        main_0p8=True,
        target=[0.1, -0.1],
    )


def check(data, features=None):
    validate_role_frame(
        data, FEATURES if features is None else features, "target", "tuning", [2022], 2
    )


def test_approved_role_shape_and_negative_observation_allowed():
    check(frame())


@pytest.mark.parametrize(
    "change",
    [
        {"role": "learning"},
        {"issue_cutoff_utc": "2023-01-01"},
        {"main_0p8": False},
        {"main_0p8": None},
        {"past_0": np.nan},
        {"target": np.inf},
        {"target": 1.1},
        {"grid_id": None},
    ],
)
def test_invalid_role_time_quality_and_missingness_rejected(change):
    with pytest.raises(ValueError):
        check(frame().assign(**change))


def test_duplicate_cell_time_rejected():
    with pytest.raises(ValueError):
        check(frame().assign(grid_id="A"))


def test_future_target_cannot_be_predictor():
    with pytest.raises(ValueError):
        check(frame(), FEATURES[:-1] + ["target"])


def test_raw_prediction_errors_not_clipped():
    result = regression_errors([0.1, 0.4], [0.2, 1.2])
    assert result["mae"] == pytest.approx(0.45)
    assert result["rmse"] == pytest.approx(np.sqrt(0.325))


def test_nonfinite_prediction_fails_instead_of_producing_nan_metric():
    with pytest.raises(ValueError):
        regression_errors([0.1], [np.nan])
