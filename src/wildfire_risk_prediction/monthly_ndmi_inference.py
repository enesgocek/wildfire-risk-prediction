"""Internal prepared-input contract; observations, units and chronology precede inference."""

import math
import re
from collections.abc import Mapping
from datetime import timedelta

import pandas as pd

from wildfire_risk_prediction.monthly_ndmi_candidate_assessment import DecodedPredictor

WEATHER = [
    "temperature_mean_c",
    "temperature_min_c",
    "temperature_max_c",
    "dewpoint_mean_c",
    "wind_speed_mean_ms",
    "wind_speed_max_ms",
    "soil_water_layer_1_mean",
] + [f"rain_{h}h_nonnegative_mm" for h in (24, 72, 168, 336)]
LANDSCAPE = [
    "forest_fraction",
    "shrub_fraction",
    "herbaceous_fraction",
    "agriculture_fraction",
    "urban_fraction",
    "water_fraction",
    "natural_vegetation_fraction",
    "elevation_mean_m",
    "elevation_std_m",
    "slope_mean_deg",
    "northness_mean",
    "eastness_mean",
]
VEGETATION = [f"vegetation_{d}d_{name}" for d in (30, 60) for name in ("ndvi", "ndmi")]
FEATURES = WEATHER + LANDSCAPE + VEGETATION + ["known_endpoint_lead_days"]
METHODS = {
    "weather": "era5_land_past_v1/weather_model_v1",
    "vegetation": "landsat_seasonal_window_v1",
    "landscape": "landscape_retro_v1",
}


def feature_units(name):
    if name.startswith("temperature_") or name == "dewpoint_mean_c":
        return "degC"
    if name.startswith("wind_speed_"):
        return "m/s"
    if name == "soil_water_layer_1_mean":
        return "m3/m3"
    if name.startswith("rain_"):
        return "mm"
    if name in ("elevation_mean_m", "elevation_std_m"):
        return "m"
    if name == "slope_mean_deg":
        return "degree"
    if name == "known_endpoint_lead_days":
        return "day"
    return "1"


def utc(value):
    stamp = pd.Timestamp(value)
    if pd.isna(stamp) or stamp.tzinfo is None or stamp.utcoffset().total_seconds() != 0:
        raise ValueError("explicit_UTC_required")
    return stamp


def scheduled_endpoint(cutoff):
    """First month-reset weekly cutoff at least 30 days after the reference."""
    endpoint = cutoff + timedelta(days=30)
    while endpoint.day not in (1, 8, 15, 22, 29):
        endpoint += timedelta(days=1)
    return endpoint


def prepare_features(payload, allowed_grids):
    """Inspect a server-built payload; this function cannot attest an arbitrary caller's claims."""
    errors, flags, values = [], [], {}
    permitted = {
        "grid_id",
        "reference_cutoff_utc",
        "issued_at_utc",
        "target_endpoint_utc",
        "mode",
        "sources",
    }
    if not isinstance(payload, Mapping) or set(payload) != permitted:
        return {"ready": False, "errors": ["unexpected_or_missing_payload_fields"], "frame": None}
    mode = payload["mode"]
    if mode not in ("retrospective_replay", "prospective_candidate"):
        errors.append("unknown_execution_mode")
    if payload["grid_id"] not in allowed_grids:
        errors.append("grid_not_in_retained_research_scope")
    try:
        cutoff, issued, endpoint = [
            utc(payload[key])
            for key in ("reference_cutoff_utc", "issued_at_utc", "target_endpoint_utc")
        ]
    except (TypeError, ValueError):
        return {"ready": False, "errors": ["invalid_time_contract"], "frame": None}
    if cutoff != cutoff.normalize() or endpoint != endpoint.normalize() or cutoff > issued:
        errors.append("invalid_reference_or_endpoint_time")
    if cutoff.day not in (1, 8, 15, 22, 29) or endpoint != scheduled_endpoint(cutoff):
        errors.append("monthly_sampling_schedule_mismatch")
    if cutoff.year == 2025:
        errors.append("2025_final_reference_closed")
    lead = (endpoint - cutoff).total_seconds() / 86400
    if lead not in (30, 31, 32, 35, 36):
        errors.append("unsupported_monthly_endpoint")
    if mode == "prospective_candidate" and endpoint <= issued:
        errors.append("target_endpoint_not_in_future")
    sources = payload["sources"]
    if not isinstance(sources, Mapping) or set(sources) != set(METHODS):
        return {
            "ready": False,
            "errors": errors + ["source_groups_missing_or_unexpected"],
            "frame": None,
        }
    for group, fields in (
        ("weather", WEATHER),
        ("vegetation", VEGETATION),
        ("landscape", LANDSCAPE),
    ):
        source = sources[group]
        if not isinstance(source, Mapping):
            return {"ready": False, "errors": ["invalid_source_structure"], "frame": None}
        if source.get("method") != METHODS[group]:
            errors.append(group + "_preprocessing_method_not_matched")
        if source.get("spatial_support") != "native_pixels_AOI_area_weighted":
            errors.append(group + "_spatial_support_not_matched")
        raw, units = source.get("values", {}), source.get("units", {})
        if not isinstance(raw, Mapping) or not isinstance(units, Mapping):
            return {"ready": False, "errors": ["invalid_feature_structure"], "frame": None}
        if set(raw) != set(fields) or set(units) != set(fields):
            errors.append(group + "_feature_whitelist_mismatch")
        for name in fields:
            value = raw.get(name)
            if type(value) not in (int, float) or not math.isfinite(value):
                errors.append(name + "_missing_or_nonfinite")
                continue
            if units.get(name) != feature_units(name):
                errors.append(name + "_unit_mismatch")
            if (name in VEGETATION or name in ("northness_mean", "eastness_mean")) and abs(
                value
            ) > 1 + 1e-7:
                errors.append(name + "_outside_index_bounds")
            if name.endswith("_fraction") and not 0 <= value <= 1 + 1e-7:
                errors.append(name + "_outside_fraction_bounds")
            if (
                name.startswith("rain_")
                or name.startswith("wind_speed_")
                or name == "elevation_std_m"
            ) and value < 0:
                errors.append(name + "_negative")
            values[name] = float(value)
        if mode == "prospective_candidate":
            try:
                observed = utc(source["observed_available_by_utc"])
                evidence = source.get("availability_evidence_sha256", "")
                if (
                    observed > issued
                    or not isinstance(evidence, str)
                    or not re.fullmatch(r"[0-9a-f]{64}", evidence)
                ):
                    errors.append(group + "_availability_after_issue_or_unproven")
            except (KeyError, TypeError, ValueError):
                errors.append(group + "_availability_evidence_missing")
    weather = sources["weather"]
    if weather.get("full_valid_area") is not True:
        errors.append("weather_full_area_support_missing")
    try:
        expected = {
            "window_start_utc": cutoff - timedelta(hours=24),
            "window_end_exclusive_utc": cutoff,
            "last_sample_utc": cutoff - timedelta(hours=1),
        }
        if any(utc(weather[key]) != value for key, value in expected.items()):
            errors.append("weather_24h_window_mismatch")
        if utc(weather["rain_interval_end_utc"]) != cutoff - timedelta(hours=1):
            errors.append("rain_interval_end_mismatch")
        for hours in (24, 72, 168, 336):
            if utc(weather[f"rain_{hours}h_start_exclusive_utc"]) != cutoff - timedelta(
                hours=hours + 1
            ):
                errors.append(f"rain_{hours}h_window_mismatch")
    except (KeyError, TypeError, ValueError):
        errors.append("weather_window_evidence_missing")
    vegetation = sources["vegetation"]
    for days in (30, 60):
        try:
            window = vegetation["windows"][str(days)]
            support = window["support_to_aoi_ratio"]
            if type(support) not in (int, float) or not math.isfinite(support) or support < 0.8:
                errors.append(f"vegetation_{days}d_support_below_main_rule")
            if support > 1 + 1e-7:
                flags.append(f"vegetation_{days}d_support_above_one_preserved")
            start, end, latest = [
                utc(window[key])
                for key in ("start_utc", "end_exclusive_utc", "latest_batch_acquisition_utc")
            ]
            if (
                start != cutoff - timedelta(days=days)
                or end != cutoff
                or not start <= latest < cutoff
            ):
                errors.append(f"vegetation_{days}d_past_window_mismatch")
        except (KeyError, TypeError, ValueError):
            errors.append(f"vegetation_{days}d_window_evidence_missing")
    if sources["landscape"].get("reference_year") != 2017:
        errors.append("landscape_reference_version_changed")
    values["known_endpoint_lead_days"] = int(lead) if math.isfinite(lead) else None
    frame = (
        pd.DataFrame([[values[name] for name in FEATURES]], columns=FEATURES)
        if not errors
        else None
    )
    return {
        "ready": not errors,
        "errors": errors,
        "flags": flags,
        "frame": frame,
        "mode": mode,
        "reference_cutoff_utc": cutoff.isoformat(),
        "issued_at_utc": issued.isoformat(),
        "target_window_start_utc": (endpoint - timedelta(days=30)).isoformat(),
        "target_endpoint_utc": endpoint.isoformat(),
        "reference_age_days": (issued - cutoff).total_seconds() / 86400,
        "target_window_has_started_at_issue": endpoint - timedelta(days=30) < issued,
        "production_admission": False,
    }


def predict_prepared(payload, allowed_grids, model, output_mode, tree_count):
    prepared = prepare_features(payload, allowed_grids)
    frame = prepared.pop("frame")
    if not prepared["ready"]:
        return dict(prepared, predicted_future_30d_ndmi=None, model_executed=False)
    predicted = DecodedPredictor(model, output_mode).predict(frame, iteration_range=(0, tree_count))
    value = float(predicted[0])
    if not math.isfinite(value):
        raise ValueError("nonfinite_model_output")
    return dict(
        prepared,
        predicted_future_30d_ndmi=value,
        model_executed=True,
        prediction_outside_index_bounds=abs(value) > 1,
        prediction_clipped=False,
    )
