"""Quality choices preserve unknown values and keep raw support overshoot visible."""

import numpy as np
import pandas as pd
import pytest

from wildfire_risk_prediction.monthly_ndmi_quality import selected_masks
from wildfire_risk_prediction.weather_policy import MODEL_FEATURES


@pytest.fixture
def parts():
    keys = {"grid_id": ["a", "b"], "issue_cutoff_utc": ["2022-01-01T00:00:00+00:00"] * 2}
    x = pd.DataFrame(
        {
            **keys,
            "known_endpoint_lead_days": [31, 31],
            "input_support_ratio_above_one_any": [True, False],
        }
    )
    for days in (30, 60):
        for index in ("ndvi", "ndmi"):
            x[f"vegetation_{days}d_{index}"] = [0.2, 0.3]
        x[f"vegetation_{days}d_support_to_aoi_ratio"] = [1.01, 0.7]
    y = pd.DataFrame(
        {
            **keys,
            "candidate_future_30d_ndmi": [0.1, 0.2],
            "target_observed": [True, True],
            "target_support_to_aoi_ratio": [0.98, 0.7],
            "target_support_ratio_above_one": [False, False],
        }
    )
    w = pd.DataFrame(
        {
            **keys,
            **{name: [1.0, 1.0] for name in MODEL_FEATURES},
            "weather_primary_eligible": [True, True],
        }
    )
    return x, y, w


def test_selected_main_and_sensitivity_masks_keep_raw_rows(parts):
    x, y, w = parts
    before = x.copy(deep=True)
    result = selected_masks(x, y, w, np.array([True, True]), True)
    assert result.main_0p8.tolist() == [True, False]
    assert result.sensitivity_0p5.tolist() == [True, True]
    assert result.sensitivity_0p95.tolist() == [True, False]
    assert result.selected_main_exclusion_bits.tolist() == [0, 16]
    assert result.support_ratio_above_one_any.tolist() == [True, False]
    assert len(result) == 2 and not result.training_execution_authorized.any()
    pd.testing.assert_frame_equal(x, before)


@pytest.mark.parametrize(
    "change,bit", [("boundary", 1), ("feature", 2), ("target", 4), ("weather", 8)]
)
def test_each_primary_exclusion_is_explicit(parts, change, bit):
    x, y, w = parts
    within = change != "boundary"
    if change == "feature":
        x.loc[0, "vegetation_30d_ndmi"] = np.nan
    if change == "target":
        y.loc[0, "candidate_future_30d_ndmi"] = np.nan
        y.loc[0, "target_observed"] = False
    if change == "weather":
        w.loc[0, "weather_primary_eligible"] = False
    result = selected_masks(x, y, w, np.array([True, True]), within)
    assert not result.main_0p8.iloc[0]
    assert result.selected_main_exclusion_bits.iloc[0] == bit


def test_quality_cannot_align_unrelated_keys_silently(parts):
    x, y, w = parts
    y.loc[0, "grid_id"] = "other"
    with pytest.raises(ValueError, match="aligned keys"):
        selected_masks(x, y, w, np.array([True, True]), True)
