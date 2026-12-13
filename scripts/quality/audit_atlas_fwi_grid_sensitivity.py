"""Compare 0.25° and 0.5° sampling on the same historical CEMS FWI fields."""

import json
from datetime import UTC, datetime, timedelta

import numpy as np
import rasterio

from scripts.quality.audit_atlas_nasa_fwi import SAMPLES
from scripts.quality.audit_atlas_noaa_fwi import sample_points
from scripts.web.serve_forest_planner import ROOT, build_planner
from wildfire_risk_prediction.core_transfer import digest

FILE = ROOT / "data/raw/external/cems_fwi_pilot_v1/ff72cf1a14e9faea5681118fe8888717.nc"
RECEIPT = ROOT / "configs/fwi_delivery_quality_review_v1.json"
START = datetime(2022, 6, 1, tzinfo=UTC)


def compare(fine, coarse):
    valid = np.isfinite(fine) & (fine >= 0) & np.isfinite(coarse) & (coarse >= 0)
    native = fine[valid].astype("float64")
    regional = coarse[valid].astype("float64")
    differences = np.abs(native - regional)
    return {
        "point_days": int(fine.size),
        "both_available_point_days": int(valid.sum()),
        "native_025_valid_point_days": int((np.isfinite(fine) & (fine >= 0)).sum()),
        "coarse_050_valid_point_days": int((np.isfinite(coarse) & (coarse >= 0)).sum()),
        "native_fwi_range": [float(native.min()), float(native.max())],
        "coarse_fwi_range": [float(regional.min()), float(regional.max())],
        "equal_fwi_point_days": int((differences == 0).sum()),
        "median_absolute_difference_fwi": float(np.median(differences)),
        "p90_absolute_difference_fwi": float(np.quantile(differences, 0.9)),
        "maximum_absolute_difference_fwi": float(differences.max()),
    }


def main():
    receipt = json.loads(RECEIPT.read_bytes())
    sha256 = digest(FILE)
    if (
        receipt["scope"] != "one_received_June_2022_FWI_file_quality_only"
        or not receipt["local_value_quality_read_authorized"]
        or sha256 != receipt["source_file_sha256"]
    ):
        raise ValueError("The original June 2022 CEMS reference is required.")

    with rasterio.open(FILE) as dataset:
        stamps = [
            datetime.fromtimestamp(float(dataset.tags(band)["NETCDF_DIM_valid_time"]), tz=UTC)
            for band in range(1, dataset.count + 1)
        ]
        if (
            stamps != [START + timedelta(days=day) for day in range(30)]
            or dataset.tags(1)["NETCDF_VARNAME"] != "fwinx"
            or (dataset.height, dataset.width, dataset.res) != (21, 49, (0.25, 0.25))
            or dataset.xy(0, 0) != (25, 40)
            or dataset.xy(20, 48) != (37, 35)
        ):
            raise ValueError("Unexpected CEMS time, variable or spatial axes.")
        grid = dataset.read(masked=True).filled(np.nan)
    latitude = np.arange(40, 34.75, -0.25)
    longitude = np.arange(25, 37.25, 0.25)

    planner, _ = build_planner(recorded_evidence=False)
    centers = [geometry.representative_point() for geometry in planner.locations.geometries]
    coordinates = [*SAMPLES.values(), *((point.x, point.y) for point in centers)]
    _, _, fine = sample_points(coordinates, latitude, longitude, grid)
    _, _, coarse = sample_points(coordinates, latitude[::2], longitude[::2], grid[:, ::2, ::2])
    count = len(SAMPLES)
    report = {
        "status": "historical_CEMS_grid_sensitivity_only",
        "local_reference_sha256": sha256,
        "nominal_first_day": stamps[0].date().isoformat(),
        "nominal_last_day": stamps[-1].date().isoformat(),
        "nearest_grid_sampling": {"native_spacing_degrees": 0.25, "sparse_spacing_degrees": 0.5},
        "atlas_representative_points": len(centers),
        "atlas_representative_point_comparison": compare(fine[:, count:], coarse[:, count:]),
        "four_sample_points": {
            name: compare(fine[:, i], coarse[:, i]) for i, name in enumerate(SAMPLES)
        },
        "noaa_forecast_values_used": False,
        "production_admission": False,
    }
    now = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    folder = ROOT / "outputs/reports/dataset/atlas_fwi_grid_sensitivity_v1" / now
    folder.mkdir(parents=True)
    path = folder / "report.json"
    path.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(path.relative_to(ROOT))
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
