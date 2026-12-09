"""Inspect local NASA forecast files without admitting them to the atlas."""

import argparse
import json
import re
from datetime import UTC, datetime
from uuid import uuid4

import numpy as np
from scipy.io import netcdf_file

from scripts.web.serve_forest_planner import ROOT, build_planner
from wildfire_risk_prediction.core_transfer import digest

DATA = ROOT / "outputs/cache/atlas_nasa_fwi"
SOURCE = "https://portal.nccs.nasa.gov/datashare/GlobalFWI/v2.0/"
SAMPLES = {
    "Antalya": (30.6, 37.05),
    "Izmir": (27.1, 38.35),
    "Mersin": (34.5, 36.9),
    "Mugla": (28.3, 37.1),
}


def points_for(lon, lat, coords, values):
    if any(not (lon[0] <= x <= lon[-1] and lat[0] <= y <= lat[-1]) for x, y in coords):
        raise ValueError("requested coordinates outside NASA grid")
    xs, ys = np.asarray(coords).T
    cols = np.abs(lon[None, :] - xs[:, None]).argmin(axis=1)
    rows = np.abs(lat[None, :] - ys[:, None]).argmin(axis=1)
    return lon[cols], lat[rows], values[rows, cols]


def inspect_file(path, places, cells):
    match = re.fullmatch(r"FWI\.GEOS-5\.Daily\.Default\.(2026\d{4}00)\.(2026\d{4})\.nc", path.name)
    if not match or not 0 < path.stat().st_size <= 20 * 1024 * 1024:
        raise ValueError("unexpected file for 2026 NASA run probe")
    run = datetime.strptime(match[1], "%Y%m%d%H").replace(tzinfo=UTC)
    day = datetime.strptime(match[2], "%Y%m%d").date()
    lead = (day - run.date()).days
    if not 1 <= lead <= 8:
        raise ValueError("unexpected NASA lead")
    with netcdf_file(path, mmap=False) as nc:
        if nc.Title != b"Global Fire Weather Database" or nc.Name != b"Default":
            raise ValueError("unexpected NASA dataset identity")
        lon = nc.variables["lon"]
        lat = nc.variables["lat"]
        fwi = nc.variables["GEOS-5_FWI"]
        if (
            lon.units != b"degrees_east"
            or lat.units != b"degrees_north"
            or fwi.dimensions != ("time", "lat", "lon")
            or fwi.units != b""
            or fwi.missing_value != b"NaN"
            or fwi.shape != (1, 533, 1152)
            or not np.array_equal(lon[:], -180 + np.arange(1152) * 0.3125)
            or not np.array_equal(lat[:], -58 + np.arange(533) * 0.25)
        ):
            raise ValueError("unexpected NASA FWI schema or grid")
        # The numeric time coordinate does not carry a calendar origin.
        x, y, z = points_for(lon[:], lat[:], list(places.values()), fwi[0])
        _, _, cell_values = points_for(lon[:], lat[:], cells, fwi[0])
        covered = int((np.isfinite(cell_values) & (cell_values >= 0)).sum())
        return {
            "filename": path.name,
            "file_sha256": digest(path),
            "file_bytes": path.stat().st_size,
            "run_from_documented_filename_utc": run.isoformat(),
            "valid_date_from_documented_filename": day.isoformat(),
            "lead_days": lead,
            "netcdf_history_clock_without_timezone": nc.History.decode(),
            "netcdf_time_units": nc.variables["time"].units.decode(),
            "netcdf_time_calendar": nc.variables["time"].calendar.decode(),
            "publication_time_verified": False,
            "point_coverage": {
                name: {
                    "native_longitude": float(a),
                    "native_latitude": float(b),
                    "fwi": float(c) if np.isfinite(c) and c >= 0 else None,
                }
                for name, a, b, c in zip(places, x, y, z, strict=True)
            },
            "study_representative_points_with_fwi": covered,
            "study_representative_points": len(cells),
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("filename", nargs="+")
    args = parser.parse_args()
    if len(args.filename) > 8 or any(name != (DATA / name).name for name in args.filename):
        parser.error("Use up to eight filenames from outputs/cache/atlas_nasa_fwi")
    planner, _ = build_planner()
    points = [geometry.representative_point() for geometry in planner.locations.geometries]
    cells = [(point.x, point.y) for point in points]
    records = [inspect_file(DATA / name, SAMPLES, cells) for name in args.filename]
    rows = {
        "status": "experimental_source_probe_not_production",
        "source": SOURCE,
        "filename_guide": SOURCE + "20181216.README.txt",
        "native_spacing_degrees": {"longitude": 0.3125, "latitude": 0.25},
        "sample_coordinates_lon_lat": SAMPLES,
        "native_point_rule": "nearest per angular axis; preserve missing without neighbor fallback",
        "safety_or_ignition_probability": False,
        "records": records,
    }
    now = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    output = ROOT / "outputs/reports/dataset/atlas_nasa_fwi_probe_v1" / f"{now}_{uuid4().hex[:8]}"
    output.mkdir(parents=True)
    (output / "readback.json").write_text(
        json.dumps(rows, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    for record in records:
        values = {key: value["fwi"] for key, value in record["point_coverage"].items()}
        print(
            record["valid_date_from_documented_filename"],
            record["study_representative_points_with_fwi"],
            values,
        )
    print(output.relative_to(ROOT))


if __name__ == "__main__":
    main()
