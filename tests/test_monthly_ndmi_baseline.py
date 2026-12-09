"""Synthetic examples only; never score the project's real observations in tests."""

import numpy as np
import pytest

from wildfire_risk_prediction.monthly_ndmi_baseline import persistence_reference


def test_reference_and_hand_calculated_errors():
    past = np.array([0.2, 0.2])
    predicted, result = persistence_reference(past, [0.1, 0.4])
    np.testing.assert_array_equal(predicted, past)
    assert result["mae"] == pytest.approx(0.15)
    assert result["rmse"] == pytest.approx(np.sqrt(0.025))
    assert result["rows"] == 2
    predicted[0] = 0.0
    assert past[0] == 0.2


def test_valid_zero_and_negative_indices_are_observations():
    _, result = persistence_reference([0.0, -0.2], [0.0, -0.2])
    assert result["rows"] == 2 and result["mae"] == result["rmse"] == 0


@pytest.mark.parametrize(
    "past,actual",
    [
        ([], []),
        ([0.1], [0.1, 0.2]),
        ([[0.1]], [[0.1]]),
        ([float("nan")], [0.1]),
        ([0.1], [float("inf")]),
        ([1.1], [0.1]),
    ],
)
def test_invalid_shapes_missingness_and_index_bounds_rejected(past, actual):
    with pytest.raises(ValueError):
        persistence_reference(past, actual)
