"""Audit the 1 December NDMI inputs for three fixed non-Muğla cells."""

import argparse
from datetime import UTC, datetime, timedelta
from io import BytesIO
from pathlib import Path
from shutil import copyfile
from uuid import uuid4
from zipfile import ZipFile

import h5py
import numpy as np
import pandas as pd
from rasterio.errors import RasterioIOError
from shapely.geometry import shape
from xgboost import XGBRegressor

from scripts.quality.audit_atlas_autumn_ndmi import CELLS, local_arrays
from scripts.quality.audit_atlas_ndmi_availability import (
    conservative_timestamp,
    request_asset_receipts,
)
from scripts.quality.audit_atlas_ndmi_panel import PRODUCT_ID, catalogue
from scripts.quality.audit_izmir_usgs_landsat import summarize
from scripts.quality.recheck_mugla_ndmi_available_inputs import (
    PLAN,
    read_landscape,
    require,
    verify_files,
)
from scripts.quality.run_landsat_spatial_compatibility import safe_scenes, save
from scripts.quality.verify_mugla_ndmi_december_reference import GEOMETRY_SHA, REFERENCE
from scripts.web.serve_forest_planner import ROOT, load
from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.era5_land_arco_point import (
    GROUPS,
    UNITS,
    expected_times,
    summarize_point,
    text_attribute,
)
from wildfire_risk_prediction.landsat_local_pilot import BudgetHTTP, PilotStop
from wildfire_risk_prediction.monthly_ndmi_candidate_assessment import DecodedPredictor
from wildfire_risk_prediction.monthly_ndmi_inference import FEATURES, scheduled_endpoint
from wildfire_risk_prediction.weather_policy import AREA_TOLERANCE, NEGATIVE_RAIN_TOLERANCE_MM

SCOPE = {key: CELLS[key] for key in ("Antalya", "Izmir", "Mersin")}
BASE = ROOT / "outputs/reports/dataset/atlas_ndmi_december_provinces_v1"


def satellite_cell(out, geo, province, http):
    retained = ROOT / "outputs/cache/atlas_dec1_three_provinces_v1" / province
    dates = (REFERENCE, REFERENCE)
    official, official_log = catalogue("usgs", geo, dates, out, [retained], local_only=False)
    mirror, mirror_log = catalogue("mirror", geo, dates, out, [retained], local_only=False)
    eligible, late = set(), []
    for key, row in official.items():
        processed = datetime.strptime(row["id"].split("_")[4], "%Y%m%d").date()
        if processed < REFERENCE.date():
            eligible.add(key)
        else:
            late.append(row["id"])
    require(eligible and eligible <= mirror.keys(), "pre_reference_USGS_scene_missing_in_mirror")
    scenes = [
        row
        for row in safe_scenes(load(out / "mirror_catalog.json"), geo, REFERENCE)
        if PRODUCT_ID.fullmatch(row["id"])[1] in eligible
    ]
    require(len(scenes) == len(eligible), "source_scene_set_changed")
    heads = request_asset_receipts({url for row in scenes for url in row["assets"].values()})
    save(out / "asset_heads.json", heads)
    selected, times, excluded = [], {}, []
    for scene in scenes:
        dated = {
            **scene,
            "catalog_created": scene["processing_metadata"]["created"],
            "catalog_updated": scene["processing_metadata"]["updated"],
        }
        stamp = conservative_timestamp(dated, heads)
        if stamp is None or stamp >= REFERENCE:
            excluded.append(scene["id"])
        else:
            selected.append(scene)
            times[scene["id"]] = stamp.isoformat()
    proof = {
        "official_catalogue": official_log,
        "mirror_catalogue": mirror_log,
        "late_processed_official_scenes": sorted(late),
        "excluded_by_asset_time": sorted(excluded),
        "selected_scene_timestamps": times,
        "asset_heads_sha256": digest(out / "asset_heads.json"),
    }
    # Check both window memberships before opening any raster data.
    recent = REFERENCE - timedelta(days=30)
    if not any(datetime.fromisoformat(row["datetime"]) >= recent for row in selected):
        return proof | {"status": "empty_pre_reference_30d_window"}
    arrays, weights, _ = local_arrays(geo, selected, http, out)
    windows, values = summarize(
        [
            (datetime.fromisoformat(row["datetime"]), pair)
            for row, pair in zip(selected, arrays, strict=True)
        ],
        weights,
        pd.Series(dtype=float),
        reference=REFERENCE,
    )
    return proof | {
        "windows": windows,
        "values": None if values is None else values.to_dict(),
        "status": "ready" if values is not None else "satellite_support_below_0p8",
        "raster_cutout_sha256": {p.name: digest(p) for p in out.glob("*.npz")},
        "observed_by_utc": datetime.now(UTC).isoformat(),
    }


def satellite():
    stamp = datetime.now(UTC)
    out = BASE / (stamp.strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    out.mkdir(parents=True)
    print(out.relative_to(ROOT), flush=True)
    geometry = ROOT / "data/interim/grid_aoi_parts.geojson"
    require(digest(geometry) == GEOMETRY_SHA, "grid_geometry_changed")
    cells = {
        item["properties"]["grid_id"]: shape(item["geometry"])
        for item in load(geometry)["features"]
    }
    http = BudgetHTTP(
        {
            "original_probe_start_utc": stamp.isoformat(),
            "max_body_bytes": 192 * 1024**2,
            "max_requests": 1600,
            "max_seconds": 600,
            "prior_probe_body_bytes": 0,
            "prior_probe_request_attempts": 0,
        },
        out,
    )
    results = {}
    for province, grid in SCOPE.items():
        path = out / province
        path.mkdir()
        try:
            result = satellite_cell(path, cells[grid], province, http)
        except (PilotStop, RasterioIOError, ValueError) as exc:
            result = {
                "status": "blocked",
                "reason": str(exc)
                if not isinstance(exc, RasterioIOError)
                else "raster_read_failed",
            }
        results[province] = {"grid_id": grid, **result}
        print(province, result["status"], result.get("reason"), flush=True)
    save(
        out / "satellite.json",
        {
            "reference_utc": REFERENCE.isoformat(),
            "results": results,
            "raster_body_bytes": http.bytes,
            "raster_requests": http.requests,
        },
    )


def native_weights(grid):
    base = ROOT / "data/interim/meteorology"
    manifest = load(base / "era5_land_weights_manifest.json")
    require(manifest["parts_sha256"] == GEOMETRY_SHA, "weather_geometry_changed")
    areas_path, weights_path = (
        base / "era5_land_grid_areas.csv",
        base / "era5_land_area_weights.csv",
    )
    require(digest(areas_path) == manifest["grid_areas_sha256"], "weather_grid_areas_changed")
    require(digest(weights_path) == manifest["weights_sha256"], "weather_area_weights_changed")
    areas = pd.read_csv(areas_path)
    (i,) = areas.index[areas.grid_id.eq(grid)]
    weights = pd.read_csv(weights_path)
    subset = weights.loc[weights.grid_index.eq(i)]
    a, b, c, d, e, f = manifest["transform"]
    require(b == d == 0 and a > 0 and e < 0, "weather_grid_transform")
    result = {}
    for item in subset.itertuples():
        row, col = divmod(item.pixel_index, manifest["width"])
        key = (round(f + e * (row + 0.5), 6), round(c + a * (col + 0.5), 6))
        require(key not in result and item.area_m2 > 0, "weather_duplicate_pixel")
        result[key] = item.area_m2 / float(areas.loc[i, "area_m2"])
    require(
        np.isclose(sum(result.values()), 1, rtol=0, atol=AREA_TOLERANCE), "weather_area_coverage"
    )
    return result


def read_area_zip(path, points):
    """Read all six variables at every required source pixel without a spatial substitution."""
    cap = 10 * 1024**2
    require(0 < path.stat().st_size <= cap, "CDS_archive_byte_limit")
    timeline = expected_times(REFERENCE)
    ticks = np.array([stamp.timestamp() / 3600 for stamp in timeline])
    groups, values = set(), {point: {} for point in points}
    with ZipFile(path) as archive:
        entries = archive.infolist()
        require(
            len(entries) == len({entry.filename for entry in entries}) == 4
            and sum(entry.file_size for entry in entries) <= cap,
            "CDS_archive_layout",
        )
        for entry in entries:
            require(not entry.is_dir() and entry.filename.endswith(".nc"), "CDS_member_type")
            with h5py.File(BytesIO(archive.read(entry)), "r") as file:
                time, lat, lon = (file[name] for name in ("valid_time", "latitude", "longitude"))
                axis = time[()]
                require(
                    text_attribute(time.attrs.get("units")) == "hours since 1970-01-01"
                    and text_attribute(time.attrs.get("calendar")) == "proleptic_gregorian"
                    and axis.ndim == 1
                    and np.isfinite(axis).all()
                    and np.all(np.diff(axis) > 0),
                    "CDS_time_axis_invalid",
                )
                start = int(np.searchsorted(axis, ticks[0]))
                window = slice(start, start + len(ticks))
                require(np.array_equal(axis[window], ticks), "CDS_hours_incomplete")
                require(
                    lat.ndim == lon.ndim == 1
                    and text_attribute(lat.attrs.get("units")) == "degrees_north"
                    and text_attribute(lon.attrs.get("units")) == "degrees_east",
                    "CDS_area_coordinates",
                )
                indices = {}
                for point in points:
                    rows = np.flatnonzero(np.isclose(lat[()], point[0], rtol=0, atol=1e-8))
                    cols = np.flatnonzero(np.isclose(lon[()], point[1], rtol=0, atol=1e-8))
                    require(len(rows) == len(cols) == 1, "required_CDS_pixel_absent")
                    indices[point] = (rows[0], cols[0])
                group = frozenset(set(file) - {"valid_time", "latitude", "longitude"})
                require(group in GROUPS and group not in groups, "CDS_unexpected_variable_group")
                groups.add(group)
                for name in group:
                    dataset = file[name]
                    require(
                        dataset.shape == (len(axis), len(lat), len(lon))
                        and [list(dim.keys()) for dim in dataset.dims]
                        == [["valid_time"], ["latitude"], ["longitude"]]
                        and text_attribute(dataset.attrs.get("units")) == UNITS[name]
                        and not {"scale_factor", "add_offset"}.intersection(dataset.attrs),
                        "CDS_variable_schema",
                    )
                    fill = dataset.attrs.get("_FillValue", np.nan)
                    for point, (row, col) in indices.items():
                        series = dataset[window, row, col].astype(np.float64)
                        require(
                            np.isfinite(series).all() and not np.any(series == fill),
                            "CDS_hourly_pixel_incomplete",
                        )
                        values[point][name] = series
    require(groups == GROUPS, "CDS_six_variables_required")
    return {point: pd.DataFrame(fields, index=timeline) for point, fields in values.items()}


def weather_cell(path, grid):
    weights = native_weights(grid)
    inputs = read_area_zip(path, weights)
    per_pixel = {
        point: summarize_point(hourly, cutoff=REFERENCE) for point, hourly in inputs.items()
    }
    lead = sum(weights.values())
    fields = {}
    for name in next(iter(per_pixel.values()))["values"]:
        if not name.startswith("rain_"):
            fields[name] = (
                sum(weights[point] * item["values"][name] for point, item in per_pixel.items())
                / lead
            )
    for hours in (24, 72, 168, 336):
        rainfall = (
            sum(
                weights[point] * item["rain_quality"][str(hours)]["raw_sum_mm"]
                for point, item in per_pixel.items()
            )
            / lead
        )
        require(rainfall >= -NEGATIVE_RAIN_TOLERANCE_MM, "negative_area_weighted_rainfall")
        fields[f"rain_{hours}h_nonnegative_mm"] = max(rainfall, 0)
    return fields, {
        "observed_by_utc": datetime.now(UTC).isoformat(),
        "zip_sha256": digest(path),
        "last_sample_utc": (REFERENCE - timedelta(hours=1)).isoformat(),
        "complete_hours_per_variable_per_pixel": 336,
        "area_support": lead,
        "pixels": [
            {"latitude": lat, "longitude": lon, "area_fraction": weight}
            for (lat, lon), weight in weights.items()
        ],
    }


def score(satellite_path, weather_paths):
    source = load(satellite_path)
    require(source["reference_utc"] == REFERENCE.isoformat(), "satellite_reference_mismatch")
    require(
        {key: row["grid_id"] for key, row in source["results"].items()} == SCOPE,
        "satellite_cell_scope",
    )
    plan = load(PLAN)
    verify_files(ROOT, plan["input_hashes"])
    selection = load(ROOT / plan["model_selection"])
    model_path = ROOT / selection["model"]
    require(selection["features"] == FEATURES, "previous_model_schema_changed")
    model = XGBRegressor(n_jobs=4)
    model.load_model(model_path)
    predictor = DecodedPredictor(model, selection["output_mode"])
    endpoint = scheduled_endpoint(REFERENCE)
    start = endpoint - timedelta(days=30)
    now = datetime.now(UTC)
    out = BASE / (now.strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    out.mkdir(parents=True)
    print(out.relative_to(ROOT), flush=True)
    results = {}
    for province, grid in SCOPE.items():
        record = source["results"][province]
        results[province] = {"grid_id": grid, "status": record["status"]}
        if record["status"] != "ready":
            continue
        package = weather_paths[province]
        if package is None:
            results[province]["status"] = "missing_CDS_package"
            continue
        retained = satellite_path.parent / province
        verify_files(
            retained,
            record["raster_cutout_sha256"] | {"asset_heads.json": record["asset_heads_sha256"]},
        )
        require(
            all(
                datetime.fromisoformat(x) < REFERENCE
                for x in record["selected_scene_timestamps"].values()
            ),
            "late_satellite_scene",
        )
        path = out / f"{province}_cds.zip"
        require(0 < package.stat().st_size <= 10 * 1024**2, "CDS_archive_byte_limit")
        copyfile(package, path)
        try:
            weather, weather_proof = weather_cell(path, grid)
        except ValueError as exc:
            results[province] = {"grid_id": grid, "status": "blocked_weather", "reason": str(exc)}
            print(province, "blocked_weather", str(exc), flush=True)
            continue
        values = (
            weather
            | record["values"]
            | read_landscape(grid)
            | {"known_endpoint_lead_days": (endpoint - REFERENCE).days}
        )
        require(
            set(values) == set(FEATURES) and np.isfinite(list(values.values())).all(),
            "input_schema",
        )
        issue = datetime.now(UTC)
        require(
            max(datetime.fromisoformat(item["observed_by_utc"]) for item in (record, weather_proof))
            < issue
            < endpoint,
            "issue_time_or_target_closed",
        )
        x = pd.DataFrame([values], columns=FEATURES)
        value = float(predictor.predict(x, iteration_range=(0, selection["tree_count"]))[0])
        require(np.isfinite(value), "nonfinite_prediction")
        input_path = out / f"{province}_inputs.json"
        save(input_path, {feature: values[feature] for feature in FEATURES})
        results[province] = {
            "grid_id": grid,
            "status": "scored",
            "issue_utc": issue.isoformat(),
            "past_30d_ndmi": values["vegetation_30d_ndmi"],
            "predicted_30d_ndmi": value,
            "inputs_sha256": digest(input_path),
            "weather": weather_proof,
            "satellite_windows": record["windows"],
        }
        print(province, f"{value:.8f}", flush=True)
    verify_files(ROOT, plan["input_hashes"])
    save(
        out / "readback.json",
        {
            "reference_utc": REFERENCE.isoformat(),
            "target_start_utc": start.isoformat(),
            "target_end_utc": endpoint.isoformat(),
            "satellite_sha256": digest(satellite_path),
            "model_sha256": digest(model_path),
            "results": results,
            "target_observation_used": False,
            "production_admission": False,
        },
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--satellite", action="store_true")
    modes.add_argument("--satellite-receipt", type=Path)
    for province in SCOPE:
        parser.add_argument(f"--weather-{province.lower()}", type=Path)
    args = parser.parse_args()
    if args.satellite:
        satellite()
    else:
        weather_paths = {
            province: getattr(args, f"weather_{province.lower()}") for province in SCOPE
        }
        if not any(weather_paths.values()):
            parser.error("scoring requires at least one CDS package")
        score(args.satellite_receipt, weather_paths)


if __name__ == "__main__":
    main()
