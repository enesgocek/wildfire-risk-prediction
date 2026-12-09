"""Strict six-variable CDS ARCO point pilot, not general AOI or production admission."""

import hashlib
from datetime import timedelta
from io import BytesIO
from zipfile import ZipFile

import h5py
import numpy as np
import pandas as pd

from wildfire_risk_prediction.monthly_ndmi_inference import utc
from wildfire_risk_prediction.weather_policy import NEGATIVE_RAIN_TOLERANCE_MM

UNITS = {
    "t2m": "K",
    "d2m": "K",
    "u10": "m s**-1",
    "v10": "m s**-1",
    "swvl1": "m**3 m**-3",
    "tp": "m",
}
GROUPS = {frozenset(group) for group in (("t2m", "d2m"), ("u10", "v10"), ("swvl1",), ("tp",))}


def text_attribute(value):
    return value.decode("utf-8") if isinstance(value, bytes) else str(value)


def expected_times(cutoff):
    cutoff = utc(cutoff)
    if cutoff.year == 2025 or cutoff != cutoff.normalize():
        raise ValueError("closed_2025_or_nonmidnight_reference")
    return pd.date_range(cutoff - timedelta(hours=336), periods=336, freq="h")


def read_point_zip(path, *, cutoff, latitude, longitude, max_bytes=10 * 1024 * 1024):
    """Read only the requested 336-hour point; reject schema/unit/time ambiguity."""
    if path.stat().st_size > max_bytes:
        raise ValueError("archive_byte_limit")
    timeline = expected_times(cutoff)
    values, members, found_groups = {}, [], set()
    with ZipFile(path) as archive:
        entries = archive.infolist()
        if len(entries) != 4 or sum(item.file_size for item in entries) > max_bytes:
            raise ValueError("archive_member_count_or_expansion_limit")
        if len({item.filename for item in entries}) != 4:
            raise ValueError("duplicate_archive_member")
        for entry in entries:
            if entry.is_dir() or not entry.filename.endswith(".nc"):
                raise ValueError("unexpected_archive_member")
            raw = archive.read(entry)
            with h5py.File(BytesIO(raw), "r") as file:
                if not {"latitude", "longitude", "valid_time"} <= set(file):
                    raise ValueError("missing_coordinate_or_time")
                if any(file[name].shape != () for name in ("latitude", "longitude")):
                    raise ValueError("single_native_point_required")
                if not (
                    abs(float(file["latitude"][()]) - latitude) <= 1e-8
                    and abs(float(file["longitude"][()]) - longitude) <= 1e-8
                ):
                    raise ValueError("native_coordinate_mismatch")
                time = file["valid_time"]
                if (
                    time.shape != (336,)
                    or text_attribute(time.attrs.get("units")) != "hours since 1970-01-01"
                    or text_attribute(time.attrs.get("calendar")) != "proleptic_gregorian"
                ):
                    raise ValueError("time_units_or_shape_mismatch")
                wanted = np.array([stamp.timestamp() / 3600 for stamp in timeline])
                if not np.array_equal(time[()], wanted):
                    raise ValueError("missing_duplicate_shifted_or_unordered_hours")
                group = frozenset(set(file) - {"latitude", "longitude", "valid_time"})
                if group not in GROUPS or group in found_groups:
                    raise ValueError("unexpected_or_duplicate_variable_group")
                found_groups.add(group)
                for name in sorted(group):
                    variable = file[name]
                    if (
                        variable.shape != (336,)
                        or variable.dtype.kind not in "fi"
                        or text_attribute(variable.attrs.get("units")) != UNITS[name]
                        or "scale_factor" in variable.attrs
                        or "add_offset" in variable.attrs
                    ):
                        raise ValueError("variable_unit_shape_or_packing_mismatch")
                    array = variable[()].astype(np.float64)
                    if not np.isfinite(array).all():
                        raise ValueError("nonfinite_hourly_values")
                    fill = np.asarray(variable.attrs.get("_FillValue", np.nan)).reshape(-1)
                    if any(np.isfinite(value) and np.any(array == value) for value in fill):
                        raise ValueError("finite_fill_value_present")
                    values[name] = array
            members.append(
                {
                    "name": entry.filename,
                    "sha256": hashlib.sha256(raw).hexdigest(),
                    "bytes": len(raw),
                }
            )
    if set(values) != set(UNITS):
        raise ValueError("six_raw_variables_required")
    return pd.DataFrame(values, index=timeline), members


def summarize_point(hourly, *, cutoff):
    """Match training time arithmetic; never clip individual hourly precipitation."""
    if (
        set(hourly.columns) != set(UNITS)
        or not hourly.index.equals(expected_times(cutoff))
        or not np.isfinite(hourly.to_numpy()).all()
    ):
        raise ValueError("complete_hourly_point_contract_required")
    cutoff = utc(cutoff)
    recent = hourly.iloc[-24:]
    speed = np.sqrt(recent.u10.to_numpy() ** 2 + recent.v10.to_numpy() ** 2)
    result = {
        "temperature_mean_c": float(recent.t2m.mean() - 273.15),
        "temperature_min_c": float(recent.t2m.min() - 273.15),
        "temperature_max_c": float(recent.t2m.max() - 273.15),
        "dewpoint_mean_c": float(recent.d2m.mean() - 273.15),
        "wind_speed_mean_ms": float(speed.mean()),
        "wind_speed_max_ms": float(speed.max()),
        "soil_water_layer_1_mean": float(recent.swvl1.mean()),
    }
    rain = {}
    for hours in (24, 72, 168, 336):
        raw = float(hourly.tp.iloc[-hours:].sum() * 1000)
        severe = raw < -NEGATIVE_RAIN_TOLERANCE_MM
        corrected = -NEGATIVE_RAIN_TOLERANCE_MM <= raw < 0
        result[f"rain_{hours}h_nonnegative_mm"] = None if severe else (0.0 if corrected else raw)
        rain[str(hours)] = {
            "raw_sum_mm": raw,
            "aggregate_roundoff_floored": corrected,
            "large_negative_sum": severe,
            "negative_hour_count": int(hourly.tp.iloc[-hours:].lt(0).sum()),
            "interval_start_exclusive_utc": (cutoff - timedelta(hours=hours + 1)).isoformat(),
        }
    return {
        "values": result,
        "rain_quality": rain,
        "point_values_complete": all(value is not None for value in result.values()),
        "window_start_utc": (cutoff - timedelta(hours=24)).isoformat(),
        "window_end_exclusive_utc": cutoff.isoformat(),
        "last_sample_utc": (cutoff - timedelta(hours=1)).isoformat(),
        "rain_interval_end_utc": (cutoff - timedelta(hours=1)).isoformat(),
        "precipitation_already_hourly_increment": True,
        "hourly_negative_precipitation_changed": False,
        "spatial_scope": "single_native_point_only",
        "production_admission": False,
    }
