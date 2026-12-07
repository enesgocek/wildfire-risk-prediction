import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

spec = importlib.util.spec_from_file_location(
    "replay_assembled",
    Path(__file__).resolve().parents[1] / "scripts/quality/replay_assembled_model_results.py",
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def example():
    data = pd.DataFrame(
        {
            "grid_id": ["b", "a"],
            "prediction_timestamp_utc": ["2022-01-01T00:00:00Z"] * 2,
            "x": [np.nan, 5.0],
            "weather_primary_eligible": [True, True],
            "target": [None, None],
            "accepted_L_membership": [None, None],
            "daily_observation_status": ["unknown"] * 2,
            "negative_label_permitted": [False] * 2,
        }
    )
    saved = data.loc[
        [1, 0], module.KEYS + ["target", "accepted_L_membership", "daily_observation_status"]
    ].reset_index(drop=True)
    saved["primary_weather_and_dynamic_15_eligible"] = [True, False]
    return data, saved


def test_alignment_uses_key_not_original_row_order_and_retains_nan():
    data, saved = example()
    joined, eligible = module.aligned_inputs(data, saved, ["x"])
    assert joined.grid_id.tolist() == ["a", "b"]
    assert joined.x.iloc[0] == 5.0 and np.isnan(joined.x.iloc[1])
    assert eligible.tolist() == [True, False]


@pytest.mark.parametrize(
    "change,match",
    [
        ("duplicate", "Duplicate"),
        ("missing", "Missing"),
        ("future", "2022"),
        ("target", "target"),
        ("negative", "negative"),
        ("support", "support"),
    ],
)
def test_changed_contract_fails(change, match):
    data, saved = example()
    if change == "duplicate":
        data = pd.concat([data, data.iloc[[0]]])
    elif change == "missing":
        data = data.iloc[:1]
    elif change == "future":
        saved.loc[0, "prediction_timestamp_utc"] = "2024-01-01T00:00:00Z"
    elif change == "target":
        data.loc[0, "target"] = 1
    elif change == "negative":
        data.loc[0, "negative_label_permitted"] = True
    elif change == "support":
        data.loc[1, "weather_primary_eligible"] = False
    with pytest.raises(ValueError, match=match):
        module.aligned_inputs(data, saved, ["x"])
