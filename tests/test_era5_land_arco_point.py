"""Synthetic checks for errors that can silently change serving weather meaning."""

from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile

import h5py
import numpy as np
import pytest

from wildfire_risk_prediction.era5_land_arco_point import (
    GROUPS,
    UNITS,
    expected_times,
    read_point_zip,
    summarize_point,
)

CUTOFF = "2026-11-29T00:00:00Z"


def archive(tmp_path, change=None):
    path = tmp_path / "example.zip"
    with ZipFile(path, "w", compression=ZIP_DEFLATED) as zipfile:
        for i, names in enumerate(sorted(GROUPS, key=lambda g: sorted(g))):
            stream = BytesIO()
            with h5py.File(stream, "w") as file:
                file["latitude"], file["longitude"] = 37.1, 28.3
                times = np.array([stamp.timestamp() / 3600 for stamp in expected_times(CUTOFF)])
                if change == "duplicate_hour" and i == 0:
                    times[-1] = times[-2]
                time = file.create_dataset("valid_time", data=times)
                time.attrs["units"] = "hours since 1970-01-01"
                time.attrs["calendar"] = "proleptic_gregorian"
                if change == "coordinate" and i == 0:
                    file["longitude"][()] = 28.4
                for name in names:
                    default = {
                        "t2m": 293.15,
                        "d2m": 283.15,
                        "u10": 3,
                        "v10": 4,
                        "swvl1": 0.2,
                        "tp": 0.001,
                    }[name]
                    data = np.full(336, default, dtype=float)
                    if change == "nan" and name == "t2m":
                        data[0] = np.nan
                    variable = file.create_dataset(name, data=data)
                    variable.attrs["units"] = (
                        "km/h" if change == "unit" and name == "u10" else UNITS[name]
                    )
                    if change == "packing" and name == "t2m":
                        variable.attrs["scale_factor"] = 0.1
            zipfile.writestr(f"group_{i}.nc", stream.getvalue())
    return path


def test_raw_units_speed_and_rain_intervals(tmp_path):
    frame, members = read_point_zip(archive(tmp_path), cutoff=CUTOFF, latitude=37.1, longitude=28.3)
    result = summarize_point(frame, cutoff=CUTOFF)
    assert len(members) == 4 and result["point_values_complete"]
    assert result["values"]["temperature_mean_c"] == pytest.approx(20)
    assert result["values"]["wind_speed_mean_ms"] == pytest.approx(5)
    assert result["values"]["rain_336h_nonnegative_mm"] == pytest.approx(336)
    assert result["rain_interval_end_utc"] == "2026-11-28T23:00:00+00:00"
    assert (
        result["rain_quality"]["24"]["interval_start_exclusive_utc"] == "2026-11-27T23:00:00+00:00"
    )


@pytest.mark.parametrize("change", ["duplicate_hour", "coordinate", "nan", "unit", "packing"])
def test_reject_incompatible_raw_source(tmp_path, change):
    with pytest.raises(ValueError):
        read_point_zip(archive(tmp_path, change), cutoff=CUTOFF, latitude=37.1, longitude=28.3)


def test_negative_hour_is_not_individually_clipped(tmp_path):
    frame, _ = read_point_zip(archive(tmp_path), cutoff=CUTOFF, latitude=37.1, longitude=28.3)
    frame.loc[:, "tp"] = 0.0
    frame.iloc[-2, frame.columns.get_loc("tp")] = -0.001
    frame.iloc[-1, frame.columns.get_loc("tp")] = 0.002
    result = summarize_point(frame, cutoff=CUTOFF)
    assert result["values"]["rain_24h_nonnegative_mm"] == pytest.approx(1)
    assert result["rain_quality"]["24"]["negative_hour_count"] == 1
    frame.loc[:, "tp"] = -1e-10
    assert summarize_point(frame, cutoff=CUTOFF)["values"]["rain_336h_nonnegative_mm"] == 0
    frame.loc[:, "tp"] = -0.001
    bad = summarize_point(frame, cutoff=CUTOFF)
    assert not bad["point_values_complete"] and bad["values"]["rain_24h_nonnegative_mm"] is None


def test_archive_bound_and_wrong_reference_are_rejected(tmp_path):
    path = archive(tmp_path)
    with pytest.raises(ValueError, match="byte_limit"):
        read_point_zip(path, cutoff=CUTOFF, latitude=37.1, longitude=28.3, max_bytes=1)
    with pytest.raises(ValueError):
        read_point_zip(path, cutoff="2026-11-22T00:00:00Z", latitude=37.1, longitude=28.3)
    with pytest.raises(ValueError):
        expected_times("2025-11-29T00:00:00Z")
