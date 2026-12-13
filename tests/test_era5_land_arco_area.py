"""Guard the exact cell and hour subset of a larger CDS area response."""

from datetime import timedelta
from io import BytesIO
from zipfile import ZipFile

import h5py
import numpy as np
import pytest

from scripts.quality.verify_atlas_ndmi_december_provinces import (
    NEWER,
    REFERENCE,
    output_base,
    read_area_zip,
    replay_satellite,
    scope_for,
    score,
)
from wildfire_risk_prediction.era5_land_arco_point import GROUPS, UNITS, expected_times


@pytest.mark.parametrize("reference", [REFERENCE, NEWER])
def test_area_response_checks_native_coordinates_and_excludes_outside_hours(tmp_path, reference):
    wanted = expected_times(reference)
    tick = wanted[0].timestamp() / 3600
    times = np.arange(tick - 1, tick + 337)
    path = tmp_path / "area.zip"
    with ZipFile(path, "w") as archive:
        for i, names in enumerate(GROUPS):
            stream = BytesIO()
            with h5py.File(stream, "w") as file:
                time = file.create_dataset("valid_time", data=times)
                time.attrs["units"] = "hours since 1970-01-01"
                time.attrs["calendar"] = "proleptic_gregorian"
                lat = file.create_dataset("latitude", data=[36.8, 36.9])
                lon = file.create_dataset("longitude", data=[33.7, 33.8])
                lat.attrs["units"], lon.attrs["units"] = "degrees_north", "degrees_east"
                axes = (time, lat, lon)
                for axis in axes:
                    axis.make_scale(axis.name.removeprefix("/"))
                data = np.broadcast_to(np.arange(len(times))[:, None, None], (len(times), 2, 2))
                for name in names:
                    values = file.create_dataset(name, data=data)
                    values.attrs["units"] = UNITS[name]
                    for dim, axis in zip(values.dims, axes, strict=True):
                        dim.attach_scale(axis)
            archive.writestr(f"group_{i}.nc", stream.getvalue())

    point = (36.9, 33.8)
    result = read_area_zip(path, [point], reference)[point]
    assert result.index.equals(wanted)
    assert result.t2m.tolist() == list(range(1, 337))
    with pytest.raises(ValueError, match="required_CDS_pixel_absent"):
        read_area_zip(path, [(37.0, 33.8)], reference)
    with pytest.raises(ValueError, match="CDS_hours_incomplete"):
        read_area_zip(path, [point], NEWER if reference == REFERENCE else REFERENCE)


def test_reference_scopes_are_distinct_and_use_the_original_mugla_cell():
    assert scope_for(NEWER) == scope_for(REFERENCE) | {"Mugla": "E6933_5K_V1_C546_R883"}
    assert output_base(NEWER) != output_base(REFERENCE)
    with pytest.raises(ValueError, match="unsupported_reference"):
        scope_for(NEWER + timedelta(days=1))


def test_diagnostic_coverage_and_previous_receipts_cannot_trigger_scoring(tmp_path):
    receipt = tmp_path / "test.json"
    receipt.write_text('{"coverage_only":true}')
    with pytest.raises(ValueError, match="coverage_only_receipt"):
        score(receipt, {}, NEWER)
    receipt.write_text('{"reference_utc":"2026-12-01T00:00:00+00:00"}')
    with pytest.raises(ValueError, match="satellite_reference_mismatch"):
        score(receipt, {}, NEWER)


def test_partial_or_late_satellite_evidence_stops_before_reading_arrays(tmp_path):
    with pytest.raises(ValueError, match="incomplete_mirror"):
        replay_satellite(tmp_path, {"missing_in_mirror": ["missing"]}, NEWER, None)
    for timestamps in ({}, {"test": NEWER.isoformat()}):
        with pytest.raises(ValueError, match="late_satellite_scene"):
            replay_satellite(tmp_path, {"selected_scene_timestamps": timestamps}, NEWER, None)
