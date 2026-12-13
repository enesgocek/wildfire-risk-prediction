from copy import deepcopy
from datetime import UTC, datetime

import pytest

from wildfire_risk_prediction.atlas_monthly import (
    CELL,
    SOURCE_WARNINGS,
    dated_example,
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


@pytest.fixture
def december():
    cutoff = "2026-12-01T00:00:00Z"
    observed = "2026-12-10T06:01:00Z"
    receipt = {"reference_utc": cutoff, "model_sha256": "a" * 64, "inputs_sha256": "b" * 64}
    report = {
        **receipt,
        "grid_id": CELL,
        "reference_cutoff_utc": cutoff,
        "issue_utc": "2026-12-10T06:02:00Z",
        "target_start_utc": "2026-12-02T00:00:00Z",
        "target_end_utc": "2027-01-01T00:00:00Z",
        "latest_input_observed_by_utc": observed,
        "production_admission": False,
        "target_observation_used": False,
        "past_30d_ndmi": 0.1,
        "predicted_30d_ndmi": 0.2,
        "weather": {
            "hours_per_variable": 336,
            "observed_by_utc": observed,
            "derived": {"point_values_complete": True, "window_end_exclusive_utc": cutoff},
        },
        "satellite": {
            "observed_by_utc": observed,
            "windows": {k: {"support": 0.9, "scenes": 1, "ndmi": 0.1} for k in ("30", "60")},
            "selected_scenes": [
                {
                    "id": "LC08_L2SP_179034_20261116_02_T1",
                    "latest_timestamp_utc": "2026-11-28T01:00:00Z",
                }
            ],
            "official_scene_decisions": [
                {
                    "id": "LC08_L2SP_179034_20261116_20261125_02_T1_SR",
                    "processing_date_before_reference": True,
                    "acquired_utc": "2026-11-16T08:40:00Z",
                },
                {"id": "LC08_L2SP_180034_20261123_20261202_02_T1_SR"},
            ],
        },
    }
    return report, receipt


def test_dated_example_only_visible_from_real_issue_until_exclusive_end(december):
    example = dated_example(*december)
    cell = {"unique_monthly_cell": CELL}
    assert example["last_image_utc"].startswith("2026-11-16")
    assert monthly_for_point(cell, example, datetime(2026, 12, 9, tzinfo=UTC)) is None
    assert (
        monthly_for_point(cell, example, datetime(2026, 12, 13, tzinfo=UTC))["reference_age_days"]
        == 12
    )
    assert (
        monthly_for_point(cell, example, datetime(2027, 1, 1, tzinfo=UTC))["state"]
        == "expired_example"
    )


@pytest.mark.parametrize(
    "change",
    [
        {"model_sha256": "c" * 64},
        {"grid_id": "other"},
        {"target_observation_used": True},
        {"issue_utc": "2026-12-10T06:00:00Z"},
        {"past_30d_ndmi": 0.9},
        {"target_start_utc": "2026-12-01T00:00:00Z"},
    ],
)
def test_dated_example_checks_identity_and_timing(december, change):
    record, receipt = december
    with pytest.raises(ValueError):
        dated_example(record | change, receipt)


def test_selected_scene_available_after_cutoff_is_rejected(december):
    record, receipt = december
    record["satellite"]["selected_scenes"][0]["latest_timestamp_utc"] = "2026-12-02T00:00:00Z"
    with pytest.raises(ValueError):
        dated_example(record, receipt)
