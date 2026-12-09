from copy import deepcopy
from datetime import UTC, datetime

import pytest

from wildfire_risk_prediction.atlas_monthly import (
    CELL,
    SOURCE_WARNINGS,
    monthly_example,
    monthly_for_point,
)


@pytest.fixture
def records():
    image = "2026-11-16T08:40:35+00:00"
    cutoff = "2026-11-29T00:00:00+00:00"
    satellite = {
        "grid_id": CELL,
        "reference_cutoff_utc": cutoff,
        "summaries": [
            {
                "window_days": window,
                "support_to_AOI_ratio": 1.0,
                "latest_batch_acquisition_utc": image,
                "NDMI": 0.224,
            }
            for window in (30, 60)
        ],
    }
    estimate = {
        "status": "one_authorized_current_diagnostic_not_source_or_product_admission",
        "separate_diagnostic_authorization": (
            "2026-12-09_A_single_Mugla_unadmitted_method_diagnostic"
        ),
        "production_admission": False,
        "all_location_admission": False,
        "prediction_calls": 1,
        "source_method_mismatches_preserved": list(SOURCE_WARNINGS),
        "grid_id": CELL,
        "reference_cutoff_utc": cutoff,
        "target_window_start_utc": cutoff,
        "target_endpoint_utc": "2026-12-29T00:00:00+00:00",
        "created_at_utc": "2026-12-09T16:20:05+00:00",
        "latest_satellite_acquisition_utc": image,
        "past_30d_ndmi": 0.224,
        "experimental_predicted_future_30d_ndmi": 0.242,
        "predicted_change_from_past_30d_ndmi": 0.018,
    }
    return estimate, satellite


def test_example_keeps_fixed_period_and_appears_only_for_its_cell(records):
    example = monthly_example(*records)
    now = datetime(2026, 12, 10, tzinfo=UTC)
    product = monthly_for_point({"unique_monthly_cell": CELL}, example, now)
    assert product["reference_age_days"] == 11
    assert product["target_start_utc"] == "2026-11-29T00:00:00+00:00"
    assert product["target_end_utc"] == "2026-12-29T00:00:00+00:00"
    assert monthly_for_point({"unique_monthly_cell": "neighbor"}, example, now) is None
    assert monthly_for_point({"unique_monthly_cell": None}, example, now) is None


def test_example_expires_without_displaying_old_forecast(records):
    example = monthly_example(*records)
    location = {"unique_monthly_cell": CELL}
    expired = monthly_for_point(location, example, datetime(2026, 12, 29, tzinfo=UTC))
    assert expired["state"] == "expired_example"
    assert "experimental_ndmi" not in expired
    assert monthly_for_point(location, example, datetime(2026, 12, 8, tzinfo=UTC)) is None


@pytest.mark.parametrize(
    "changes",
    [
        {"production_admission": True},
        {"source_method_mismatches_preserved": []},
        {"experimental_predicted_future_30d_ndmi": 0.5},
        {"target_endpoint_utc": "2026-12-30T00:00:00+00:00"},
    ],
)
def test_example_rejects_changed_meaning(records, changes):
    estimate, satellite = records
    with pytest.raises(ValueError):
        monthly_example(estimate | changes, satellite)


def test_example_rejects_insufficient_observation_support(records):
    estimate, satellite = deepcopy(records)
    satellite["summaries"][0]["support_to_AOI_ratio"] = 0.7
    with pytest.raises(ValueError):
        monthly_example(estimate, satellite)
