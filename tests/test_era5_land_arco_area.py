"""Guard the exact cell and hour subset of a larger CDS area response."""

from io import BytesIO
from zipfile import ZipFile

import h5py
import numpy as np
import pytest

from scripts.quality.verify_atlas_ndmi_december_provinces import REFERENCE, read_area_zip
from wildfire_risk_prediction.era5_land_arco_point import GROUPS, UNITS, expected_times


def test_area_response_checks_native_coordinates_and_excludes_outside_hours(tmp_path):
    wanted = expected_times(REFERENCE)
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
    result = read_area_zip(path, [point])[point]
    assert result.index.equals(wanted)
    assert result.t2m.tolist() == list(range(1, 337))
    with pytest.raises(ValueError, match="required_CDS_pixel_absent"):
        read_area_zip(path, [(37.0, 33.8)])
