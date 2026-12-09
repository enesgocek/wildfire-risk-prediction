"""Synthetic serving-input checks, never an external-source compatibility claim."""

from datetime import timedelta

import numpy as np
import pandas as pd
import pytest

from wildfire_risk_prediction.monthly_ndmi_inference import (
    FEATURES,
    LANDSCAPE,
    METHODS,
    VEGETATION,
    WEATHER,
    feature_units,
    predict_prepared,
    prepare_features,
)


def payload(cutoff="2026-12-08T00:00:00Z"):
    cutoff = pd.Timestamp(cutoff)
    sources = {}
    for group, fields in (
        ("weather", WEATHER),
        ("vegetation", VEGETATION),
        ("landscape", LANDSCAPE),
    ):
        sources[group] = {
            "values": {name: 0.2 for name in fields},
            "units": {name: feature_units(name) for name in fields},
            "method": METHODS[group],
            "spatial_support": "native_pixels_AOI_area_weighted",
            "observed_available_by_utc": "2026-12-09T12:00:00Z",
            "availability_evidence_sha256": "a" * 64,
        }
    weather = sources["weather"]
    weather.update(
        full_valid_area=True,
        window_start_utc=(cutoff - timedelta(hours=24)).isoformat(),
        window_end_exclusive_utc=cutoff.isoformat(),
        last_sample_utc=(cutoff - timedelta(hours=1)).isoformat(),
        rain_interval_end_utc=(cutoff - timedelta(hours=1)).isoformat(),
    )
    for hours in (24, 72, 168, 336):
        weather[f"rain_{hours}h_start_exclusive_utc"] = (
            cutoff - timedelta(hours=hours + 1)
        ).isoformat()
    sources["vegetation"]["windows"] = {
        str(days): {
            "support_to_aoi_ratio": 0.9,
            "start_utc": (cutoff - timedelta(days=days)).isoformat(),
            "end_exclusive_utc": cutoff.isoformat(),
            "latest_batch_acquisition_utc": (cutoff - timedelta(days=2)).isoformat(),
        }
        for days in (30, 60)
    }
    sources["landscape"]["reference_year"] = 2017
    return {
        "grid_id": "A",
        "reference_cutoff_utc": cutoff.isoformat(),
        "issued_at_utc": "2026-12-09T15:00:00Z",
        "target_endpoint_utc": "2027-01-08T00:00:00Z",
        "mode": "prospective_candidate",
        "sources": sources,
    }


def test_complete_prepared_input_needs_no_future_target_or_future_quality():
    result = prepare_features(payload(), {"A"})
    assert result["ready"] and result["frame"].columns.tolist() == FEATURES
    assert result["frame"].known_endpoint_lead_days.iloc[0] == 31


@pytest.mark.parametrize(
    "change",
    [
        "unit",
        "missing",
        "future_image",
        "low_support",
        "point",
        "method",
        "availability",
        "rain_shift",
        "schedule",
        "closed_year",
        "evidence_hash",
        "malformed_sources",
    ],
)
def test_bad_prepared_input_does_not_run_the_model(change):
    data = payload()
    w, v = data["sources"]["weather"], data["sources"]["vegetation"]
    if change == "unit":
        w["units"]["wind_speed_mean_ms"] = "km/h"
    if change == "missing":
        w["values"]["rain_24h_nonnegative_mm"] = None
    if change == "future_image":
        v["windows"]["30"]["latest_batch_acquisition_utc"] = "2026-12-10T00:00:00Z"
    if change == "low_support":
        v["windows"]["30"]["support_to_aoi_ratio"] = 0.79
    if change == "point":
        w["spatial_support"] = "nearest_point"
    if change == "method":
        w["method"] = "IFS_forecast"
    if change == "availability":
        w["observed_available_by_utc"] = "2026-12-10T00:00:00Z"
    if change == "rain_shift":
        w["rain_interval_end_utc"] = "2026-12-08T00:00:00Z"
    if change == "schedule":
        data["target_endpoint_utc"] = "2027-01-07T00:00:00Z"
    if change == "closed_year":
        data["reference_cutoff_utc"] = "2025-12-08T00:00:00Z"
    if change == "evidence_hash":
        w["availability_evidence_sha256"] = "unverified"
    if change == "malformed_sources":
        data["sources"] = None

    class MustNotRun:
        def predict(self, *args, **kwargs):
            raise AssertionError("Rejected input reached the model")

    result = predict_prepared(data, {"A"}, MustNotRun(), "direct", 1200)
    assert not result["ready"] and result["predicted_future_30d_ndmi"] is None


def test_real_zero_and_support_overshoot_are_preserved():
    data = payload()
    data["sources"]["weather"]["values"]["rain_24h_nonnegative_mm"] = 0.0
    data["sources"]["vegetation"]["windows"]["30"]["support_to_aoi_ratio"] = 1.02
    result = prepare_features(data, {"A"})
    assert result["ready"] and result["flags"]
    assert result["frame"].rain_24h_nonnegative_mm.iloc[0] == 0


def test_prediction_decodes_change_and_requires_no_label():
    class Model:
        def predict(self, data, *, iteration_range):
            assert iteration_range == (0, 1200)
            return np.array([-0.03])

    result = predict_prepared(payload(), {"A"}, Model(), "delta_from_past_30d_ndmi", 1200)
    assert result["predicted_future_30d_ndmi"] == pytest.approx(0.17)
    assert result["production_admission"] is False


def test_future_target_cannot_be_smuggled_into_the_feature_dictionary():
    data = payload()
    data["sources"]["vegetation"]["values"]["target_future_30d_ndmi"] = 0.4
    assert not prepare_features(data, {"A"})["ready"]


@pytest.mark.parametrize(
    "issued,ready", [("2026-12-09T15:00:00Z", True), ("2026-12-29T00:00:00Z", False)]
)
def test_delayed_reference_keeps_real_target_period_and_rejects_expiry(issued, ready):
    data = payload("2026-11-29T00:00:00Z")
    data["target_endpoint_utc"] = "2026-12-29T00:00:00Z"
    data["issued_at_utc"] = issued
    result = prepare_features(data, {"A"})
    assert result["ready"] is ready
    assert result["target_window_start_utc"] == "2026-11-29T00:00:00+00:00"
    assert result["target_endpoint_utc"] == "2026-12-29T00:00:00+00:00"
    assert result["target_window_has_started_at_issue"]
    if ready:
        assert result["reference_age_days"] == pytest.approx(10.625)
    else:
        assert "target_endpoint_not_in_future" in result["errors"]
        assert result["frame"] is None
