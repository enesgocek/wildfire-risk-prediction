"""Read back the single authorized, dated NDMI example for the local atlas."""

import json
import math
from datetime import datetime, timedelta

from wildfire_risk_prediction.core_transfer import digest

CELL = "E6933_5K_V1_C546_R883"
SOURCE_WARNINGS = {
    "weather_preprocessing_method_not_matched",
    "vegetation_preprocessing_method_not_matched",
}


def read_artifact(root, entry):
    path = root / entry["path"]
    if digest(path) != entry["sha256"]:
        raise ValueError("monthly example source identity mismatch")
    return json.loads(path.read_bytes())


def utc(value):
    result = datetime.fromisoformat(value)
    if result.utcoffset() != timedelta(0):
        raise ValueError("monthly example date must be UTC")
    return result


def monthly_example(estimate, satellite):
    if (
        estimate.get("status")
        != "one_authorized_current_diagnostic_not_source_or_product_admission"
        or estimate["separate_diagnostic_authorization"]
        != "2026-12-09_A_single_Mugla_unadmitted_method_diagnostic"
        or estimate["production_admission"] is not False
        or estimate["all_location_admission"] is not False
        or estimate["prediction_calls"] != 1
        or set(estimate["source_method_mismatches_preserved"]) != SOURCE_WARNINGS
        or estimate["grid_id"] != CELL
        or satellite["grid_id"] != CELL
    ):
        raise ValueError("monthly example status or cell mismatch")
    cutoff = utc(estimate["reference_cutoff_utc"])
    target_from = utc(estimate["target_window_start_utc"])
    target_until = utc(estimate["target_endpoint_utc"])
    generated = utc(estimate["created_at_utc"])
    acquired = utc(estimate["latest_satellite_acquisition_utc"])
    if not (
        cutoff == utc(satellite["reference_cutoff_utc"])
        and target_until - target_from == timedelta(days=30)
        and acquired < cutoff <= target_from <= generated < target_until
        and all(
            x.hour == x.minute == x.second == x.microsecond == 0
            for x in (cutoff, target_from, target_until)
        )
    ):
        raise ValueError("monthly example chronology mismatch")
    thirty = next(row for row in satellite["summaries"] if row["window_days"] == 30)
    past = estimate["past_30d_ndmi"]
    expected = estimate["experimental_predicted_future_30d_ndmi"]
    if not (
        len(satellite["summaries"]) == 2
        and {r["window_days"] for r in satellite["summaries"]} == {30, 60}
        and all(0.8 <= r["support_to_AOI_ratio"] <= 1 + 1e-7 for r in satellite["summaries"])
        and max(utc(r["latest_batch_acquisition_utc"]) for r in satellite["summaries"]) == acquired
        and all(
            type(v) in (int, float) and math.isfinite(v) and -1 <= v <= 1 for v in (past, expected)
        )
        and math.isclose(past, thirty["NDMI"], abs_tol=1e-10, rel_tol=0)
        and math.isclose(
            expected - past,
            estimate["predicted_change_from_past_30d_ndmi"],
            abs_tol=1e-10,
            rel_tol=0,
        )
    ):
        raise ValueError("monthly example values mismatch")
    return {
        "state": "single_cell_experimental_example",
        "reference_utc": cutoff.isoformat(),
        "target_start_utc": target_from.isoformat(),
        "target_end_utc": target_until.isoformat(),
        "generated_utc": generated.isoformat(),
        "last_image_utc": acquired.isoformat(),
        "past_ndmi": past,
        "experimental_ndmi": expected,
    }


def load_monthly_example(root):
    receipt = json.loads(
        (root / "configs/monthly_ndmi_current_source_receipt_v1.json").read_bytes()
    )
    artifacts = receipt["artifacts"]
    return monthly_example(
        read_artifact(root, artifacts["diagnostic_report"]),
        read_artifact(root, artifacts["satellite_report"]),
    )


def dated_example(record, receipt):
    """Validate a saved diagnostic. The reference is not the release time."""
    cutoff = utc(record["reference_cutoff_utc"])
    issued = utc(record["issue_utc"])
    start = utc(record["target_start_utc"])
    end = utc(record["target_end_utc"])
    weather, satellite = record["weather"], record["satellite"]
    windows = satellite["windows"]
    latest = max(utc(row["observed_by_utc"]) for row in (weather, satellite))
    past, prediction = record["past_30d_ndmi"], record["predicted_30d_ndmi"]
    if not (
        record["grid_id"] == CELL
        and record["production_admission"] is False
        and record["target_observation_used"] is False
        and record["model_sha256"] == receipt["model_sha256"]
        and record["inputs_sha256"] == receipt["inputs_sha256"]
        and cutoff == utc(receipt["reference_utc"])
        and cutoff <= latest == utc(record["latest_input_observed_by_utc"]) <= issued < end
        and start == cutoff + timedelta(days=1)
        and end == start + timedelta(days=30)
        and weather["hours_per_variable"] == 336
        and weather["derived"]["point_values_complete"] is True
        and utc(weather["derived"]["window_end_exclusive_utc"]) == cutoff
        and all(0.8 <= windows[key]["support"] <= 1 + 1e-7 for key in ("30", "60"))
        and all(
            type(v) in (int, float) and math.isfinite(v) and -1 <= v <= 1
            for v in (past, prediction)
        )
        and past == windows["30"]["ndmi"]
    ):
        raise ValueError("dated monthly example mismatch")
    # Match only scenes actually used. A later, unavailable acquisition can
    # still appear in the catalogue of rejected candidates.
    acquisitions = set()
    for scene in satellite["selected_scenes"]:
        fields = scene["id"].split("_")
        (match,) = [
            row
            for row in satellite["official_scene_decisions"]
            if row["id"].split("_")[:4] == fields[:4] and row["id"].split("_")[5:7] == fields[4:]
        ]
        acquired = utc(match["acquired_utc"])
        if not (
            match["processing_date_before_reference"] is True
            and cutoff - timedelta(days=60)
            <= acquired
            <= utc(scene["latest_timestamp_utc"])
            < cutoff
        ):
            raise ValueError("invalid scene timing")
        acquisitions.add(acquired)
    for key in ("30", "60"):
        count = sum(t >= cutoff - timedelta(days=int(key)) for t in acquisitions)
        if not count or count != windows[key]["scenes"]:
            raise ValueError("monthly scene count mismatch")
    return {
        "state": "single_cell_experimental_example",
        "reference_utc": cutoff.isoformat(),
        "target_start_utc": start.isoformat(),
        "target_end_utc": end.isoformat(),
        "generated_utc": issued.isoformat(),
        "last_image_utc": max(acquisitions).isoformat(),
        "past_ndmi": past,
        "experimental_ndmi": prediction,
    }


def load_dated_example(root):
    receipt = json.loads((root / "configs/atlas_monthly_example_v2.json").read_bytes())
    return dated_example(read_artifact(root, receipt), receipt)


def monthly_for_point(location, example, now):
    if (
        not example
        or location["unique_monthly_cell"] != CELL
        or now < utc(example["generated_utc"])
    ):
        return None
    if now >= utc(example["target_end_utc"]):
        return {
            "state": "expired_example",
            "message": "Kayıtlı Muğla deneyinin tahmin dönemi sona erdi.",
        }
    return {
        **example,
        "reference_age_days": (now - utc(example["reference_utc"])).days,
        "message": "Bu Muğla hücresinde kayıtlı bir model deneyi var.",
    }
