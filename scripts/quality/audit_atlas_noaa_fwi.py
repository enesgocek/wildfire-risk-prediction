"""Check a downloaded NOAA/CPC FWI cycle against Atlas locations."""

import argparse
import json
import re
from datetime import UTC, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import h5py
import numpy as np

from scripts.quality.audit_atlas_nasa_fwi import SAMPLES
from scripts.web.serve_forest_planner import ROOT, build_planner
from wildfire_risk_prediction.core_transfer import digest

CATALOG_URL = "https://ftp.cpc.ncep.noaa.gov/CPC/ID/FWI/"
CACHE = ROOT / "outputs/cache/atlas_noaa_fwi"
ZONE = ZoneInfo("Europe/Istanbul")


def attribute(dataset, key):
    value = dataset.attrs[key]
    return value.decode("utf-8") if isinstance(value, bytes) else str(value)


def read_cycle(path, run):
    with h5py.File(path, "r") as file:
        time = file["time"]
        fwi = file["fwi"]
        creation = datetime.fromisoformat(attribute(file, "creation_date"))
        expected_origin = (run + timedelta(days=1)).strftime("days since %Y-%m-%d %H:%M:%S")
        if (
            attribute(file, "cycle_date") != run.date().isoformat()
            or attribute(file, "cycle_hour") != "00Z"
            or attribute(file, "model") != "GEFS Ensemble Mean"
            or attribute(time, "units") != expected_origin
            or attribute(time, "calendar") != "proleptic_gregorian"
            or creation.utcoffset() != timedelta(0)
            or creation < run
            or not np.array_equal(time[:], np.arange(16))
            or not np.array_equal(file["lead_day"][:], np.arange(1, 17))
        ):
            raise ValueError("NOAA forecast time metadata does not match the catalog cycle")
        latitude = file["latitude"][:]
        longitude = file["longitude"][:]
        if (
            not np.array_equal(latitude, np.arange(90, -90.5, -0.5))
            or not np.array_equal(longitude, np.arange(0, 360, 0.5))
            or fwi.shape != (16, len(latitude), len(longitude))
            or [list(dimension.keys()) for dimension in fwi.dims]
            != [["time"], ["latitude"], ["longitude"]]
            or attribute(fwi, "standard_name") != "fire_weather_index"
            or attribute(fwi, "units") != "1"
            or not np.isnan(fwi.attrs["_FillValue"]).all()
        ):
            raise ValueError("unexpected NOAA FWI axes, variable or missing data convention")
        return creation, latitude, longitude, fwi[:7]


def sample_points(points, latitude, longitude, values):
    x, y = np.asarray(points).T
    if not np.all(
        (longitude[0] <= x) & (x <= longitude[-1]) & (latitude[-1] <= y) & (y <= latitude[0])
    ):
        raise ValueError("an Atlas point is outside this forecast grid")
    rows = np.abs(y[:, None] - latitude).argmin(axis=1)
    cols = np.abs(x[:, None] - longitude).argmin(axis=1)
    selected = values[:, rows, cols]
    return rows, cols, selected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument(
        "--cycle", help="Select a listed 00Z cycle (YYYY-MM-DD). Defaults to latest."
    )
    args = parser.parse_args()
    catalog = json.loads(args.catalog.read_text(encoding="utf-8"))
    selected_day = args.cycle or catalog["dates"][0]
    if selected_day not in catalog["dates"]:
        parser.error("The requested model cycle must be listed in the catalog.")
    forecast = catalog["datasets"][selected_day]["netcdf"]
    filename = forecast["path"]
    match = re.fullmatch(r"gefs_fwi_(\d{8})_00z_ensmean\.nc", filename)
    if not match or forecast["cycle"] != "00Z":
        raise ValueError("unexpected forecast file in NOAA catalog")
    run = datetime.strptime(match[1], "%Y%m%d").replace(tzinfo=UTC)
    if run.date().isoformat() != selected_day:
        raise ValueError("catalog date does not match the selected file name")
    path = CACHE / filename
    creation, latitude, longitude, values = read_cycle(path, run)
    dates = [
        (run + timedelta(days=lead)).astimezone(ZONE).date().isoformat() for lead in range(1, 8)
    ]
    rows, cols, samples = sample_points(list(SAMPLES.values()), latitude, longitude, values)
    points = {}
    for i, name in enumerate(SAMPLES):
        points[name] = {
            "native_longitude": float(longitude[cols[i]]),
            "native_latitude": float(latitude[rows[i]]),
            "fwi": {
                day: float(value) if np.isfinite(value) and value >= 0 else None
                for day, value in zip(dates, samples[:, i], strict=True)
            },
        }
    planner, _ = build_planner(recorded_evidence=False)
    representatives = [geometry.representative_point() for geometry in planner.locations.geometries]
    matrix_rows, matrix_cols, matrix = sample_points(
        [(point.x, point.y) for point in representatives], latitude, longitude, values
    )
    now = datetime.now(UTC)
    centers = set(zip(matrix_rows.tolist(), matrix_cols.tolist(), strict=True))
    result = {
        "status": "noaa_fwi_source_assessment_only",
        "source": CATALOG_URL + filename,
        "audit_utc": now.isoformat(),
        "audit_local": now.astimezone(ZONE).isoformat(),
        "catalog_sha256": digest(args.catalog),
        "netcdf_sha256": digest(path),
        "netcdf_bytes": path.stat().st_size,
        "model_initialization_utc": run.isoformat(),
        "netcdf_creation_utc": creation.isoformat(),
        "netcdf_creation_lag_hours": (creation - run).total_seconds() / 3600,
        "release_guarantee_verified": False,
        "valid_day_rule": "CF dates agree with 00Z cycle plus forecast leads",
        "matched_sample_points": points,
        "atlas_representative_points": len(representatives),
        "distinct_noaa_centers": len(centers),
        "per_day_covered_points": dict(
            zip(dates, (np.isfinite(matrix) & (matrix >= 0)).sum(axis=1).tolist(), strict=True)
        ),
        "production_admission": False,
    }
    output_root = ROOT / "outputs/reports/dataset/atlas_noaa_fwi_audit_v1"
    folder = output_root / now.strftime("%Y%m%dT%H%M%SZ")
    folder.mkdir(parents=True)
    report = folder / "report.json"
    report.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(report.relative_to(ROOT))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
