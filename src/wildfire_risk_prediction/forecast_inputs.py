"""Validate forecast chronology and stage values without admission to model inputs."""

from datetime import UTC, datetime, timedelta
from math import isfinite

FIELDS = {
    "temperature_2m": "\u00b0C",
    "dew_point_2m": "\u00b0C",
    "wind_speed_10m": "m/s",
    "precipitation": "mm",
    "soil_moisture_0_to_7cm": "m\u00b3/m\u00b3",
}


def utc(value):
    stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if stamp.tzinfo is None:
        raise ValueError("Explicit timezone required")
    if stamp.utcoffset() != timedelta(0):
        raise ValueError("Explicit UTC required")
    return stamp


def stage_single_run(payload, *, initialization_utc, available_at_utc=None):
    origin = utc(initialization_utc)
    if payload.get("utc_offset_seconds") != 0:
        raise ValueError("UTC response required")
    hourly = payload["hourly"]
    times = []
    for text in hourly["time"]:
        stamp = datetime.fromisoformat(text)
        if stamp.tzinfo is not None and stamp.utcoffset() != timedelta(0):
            raise ValueError("Forecast timestamp offset conflicts with UTC metadata")
        times.append(stamp.replace(tzinfo=UTC))
    if times != [origin + timedelta(hours=i) for i in range(25)]:
        raise ValueError("Need 25 exact hourly steps including interval end")
    units = payload["hourly_units"]
    for field, unit in FIELDS.items():
        if units.get(field) != unit or len(hourly[field]) != 25:
            raise ValueError("Forecast field/unit/length mismatch")
        if any(
            v is not None and (type(v) not in (int, float) or not isfinite(v))
            for v in hourly[field]
        ):
            raise ValueError("Nonfinite forecast")
    rows = []
    for i, stamp in enumerate(times):
        row = dict(
            initialization_utc=origin.isoformat(),
            valid_time_utc=stamp.isoformat(),
            lead_hours=i,
            spatial_support="provider_selected_point_not_5km_area_mean",
        )
        for field in FIELDS:
            row[field] = hourly[field][i]
        row["precipitation_interval_start_utc"] = (stamp - timedelta(hours=1)).isoformat()
        row["precipitation_interval_end_utc"] = stamp.isoformat()
        rows.append(row)
    rain = [r["precipitation"] for r in rows[1:]]
    complete = all(v is not None and v >= 0 for v in rain)
    availability = utc(available_at_utc) if available_at_utc else None
    if availability and availability < origin:
        raise ValueError("Publication cannot precede initialization")
    return dict(
        status="structural_forecast_sample_only_not_model_feature_acceptance",
        initialization_utc=origin.isoformat(),
        available_at_utc=availability.isoformat() if availability else None,
        availability_timestamp_supplied=availability is not None,
        # A caller-supplied timestamp is not independent publication evidence.
        availability_verified=False,
        availability_evidence_status="not_independently_verified",
        forecast_rows=rows,
        window=dict(
            start_utc=origin.isoformat(),
            end_utc=(origin + timedelta(hours=24)).isoformat(),
            rain_interval_count=24,
            rain_24h_complete=complete,
            forecast_rain_24h_mm=sum(rain) if complete else None,
        ),
        operational_model_input_admitted=False,
        old_weather_model_v1_compatible=False,
    )


def require_available_before_issue(staged, prediction_issue_utc):
    issue = utc(prediction_issue_utc)
    available = staged.get("available_at_utc")
    if not staged.get("availability_verified") or available is None:
        raise ValueError("Publication evidence absent")
    if utc(available) > issue:
        raise ValueError("Forecast not available at prediction issue")
    if utc(staged["initialization_utc"]) > issue:
        raise ValueError("Future model run")
    return True
