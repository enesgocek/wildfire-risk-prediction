"""The delivery dictionary must not accidentally promote future QA to a predictor."""

import pytest

from wildfire_risk_prediction.monthly_ndmi_dictionary import dictionary_rows
from wildfire_risk_prediction.monthly_ndmi_final_merge_gate import feature_columns


def columns():
    return (
        ["grid_id", "issue_cutoff_utc"]
        + feature_columns()
        + [
            "target_future_30d_ndmi",
            "future_cutoff_utc",
            "future_window_start_utc",
            "role",
            "main_0p8",
            "sensitivity_0p5",
            "sensitivity_0p95",
            "selected_main_exclusion_bits",
            "support_ratio_above_one_any",
            "target_within_role_boundary",
        ]
    )


def test_complete_dictionary_has_exactly_28_inputs_and_one_target():
    rows = dictionary_rows(columns(), feature_columns(), "target_future_30d_ndmi")
    assert len(rows) == 40
    assert sum(row["use_as_primary_input"] for row in rows) == 28
    assert sum(row["role"] == "hedef" for row in rows) == 1


@pytest.mark.parametrize("problem", ["unknown_column", "missing_column", "future_input"])
def test_incomplete_or_leaking_dictionary_rejected(problem):
    schema, features = columns(), feature_columns()
    if problem == "unknown_column":
        schema.append("unknown")
    elif problem == "missing_column":
        schema.pop()
    else:
        features.append("support_ratio_above_one_any")
    with pytest.raises(ValueError):
        dictionary_rows(schema, features, "target_future_30d_ndmi")
