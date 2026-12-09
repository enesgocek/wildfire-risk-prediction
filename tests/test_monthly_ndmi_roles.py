"""Chronological purging must follow actual roles rather than every year change."""

from datetime import datetime

import pytest

from wildfire_risk_prediction.monthly_ndmi_roles import selected_role


@pytest.mark.parametrize(
    "issue,future,role,within",
    [
        ("2018-01-01", "2018-02-01", "learning", True),
        ("2019-12-08", "2020-01-08", "learning", True),
        ("2021-12-01", "2022-01-01", "learning", True),
        ("2021-12-08", "2022-01-08", "learning", False),
        ("2022-01-01", "2022-02-01", "tuning", True),
        ("2022-12-08", "2023-01-08", "tuning", False),
        ("2023-11-29", "2023-12-29", "separate_assessment", True),
        ("2023-12-29", "2024-01-29", "separate_assessment", False),
    ],
)
def test_selected_roles_and_target_boundaries(issue, future, role, within):
    result = selected_role(
        datetime.fromisoformat(issue + "T00:00:00+00:00"),
        datetime.fromisoformat(future + "T00:00:00+00:00"),
    )
    assert result["role"] == role
    assert result["target_within_role_boundary"] is within
    assert bool(result["role_exclusion_reason"]) is not within


@pytest.mark.parametrize(
    "issue,future",
    [
        ("2022-01-01T00:00:00", "2022-02-01T00:00:00+00:00"),
        ("2022-01-01T00:00:00+03:00", "2022-02-01T00:00:00+00:00"),
        ("2022-01-01T12:00:00+00:00", "2022-02-01T12:00:00+00:00"),
        ("2025-01-01T00:00:00+00:00", "2025-02-01T00:00:00+00:00"),
        ("2022-01-01T00:00:00+00:00", "2022-01-15T00:00:00+00:00"),
    ],
)
def test_invalid_time_role_or_overlapping_target_rejected(issue, future):
    with pytest.raises(ValueError):
        selected_role(datetime.fromisoformat(issue), datetime.fromisoformat(future))
