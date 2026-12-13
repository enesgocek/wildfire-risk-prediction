"""Check a downloaded NOAA/CPC FWI cycle against Atlas locations."""

import argparse
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np

from scripts.quality.audit_atlas_nasa_fwi import SAMPLES
from scripts.web.serve_forest_planner import ROOT, build_planner
from wildfire_risk_prediction.atlas_noaa_fwi import (
    CACHE_PATH,
    CATALOG_URL,
    ZONE,
    cycle_start,
    read_cycle,
)
from wildfire_risk_prediction.core_transfer import digest

CACHE = ROOT / CACHE_PATH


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
    run = cycle_start(filename)
    if run.date().isoformat() != selected_day or forecast["cycle"] != "00Z":
        raise ValueError("catalog date does not match the selected file name")
    path = CACHE / filename
    _, creation, latitude, longitude, values = read_cycle(path, run)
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
