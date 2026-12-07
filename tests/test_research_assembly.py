"""Failure cases that could otherwise silently produce misleading training rows."""

import numpy as np
import pandas as pd
import pytest

from wildfire_risk_prediction.research_assembly import assemble_inspection


def tables():
    keys = {"grid_id": ["a", "b"], "prediction_timestamp_utc": ["2022-06-01T00:00:00+00:00"] * 2}
    x = pd.DataFrame(keys | {"f" + str(i): [1.0, 2.0] for i in range(27)})
    q = pd.DataFrame(
        keys
        | {
            name: [None, None]
            for name in (
                "weather_source_last_timestamp_utc",
                "weather_source_window_end_exclusive_utc",
                "vegetation_30d_snapshot_cutoff_utc",
                "vegetation_30d_source_acquisition_latest_utc",
                "vegetation_60d_snapshot_cutoff_utc",
                "vegetation_60d_source_acquisition_latest_utc",
            )
        }
    )
    m = pd.DataFrame(
        keys
        | {
            "target": [np.nan] * 2,
            "accepted_L_membership": [np.nan] * 2,
            "daily_observation_status": ["unknown"] * 2,
            "negative_label_permitted": [False] * 2,
            "role_is_model_training_permission": [False] * 2,
            "missing_feature_count": [0] * 2,
        }
    )
    return x, q, m


def test_shuffled_metadata_joins_by_key_without_changing_feature_order():
    x, q, m = tables()
    q["evidence"] = ["for_a", "for_b"]
    result = assemble_inspection(x, q.iloc[::-1], m.iloc[::-1])
    assert result.evidence.tolist() == ["for_a", "for_b"]
    assert result.target.isna().all()


@pytest.mark.parametrize("corruption", ["duplicate", "unmatched", "target", "negative", "future"])
def test_invalid_or_promoted_rows_are_rejected(corruption):
    x, q, m = tables()
    if corruption == "duplicate":
        q.loc[1, "grid_id"] = "a"
    elif corruption == "unmatched":
        q.loc[1, "grid_id"] = "c"
    elif corruption == "target":
        m.loc[0, "target"] = 0
    elif corruption == "negative":
        m.loc[0, "negative_label_permitted"] = True
    elif corruption == "future":
        q.loc[0, "weather_source_last_timestamp_utc"] = "2022-06-01T00:00:00Z"
    with pytest.raises(ValueError):
        assemble_inspection(x, q, m)
