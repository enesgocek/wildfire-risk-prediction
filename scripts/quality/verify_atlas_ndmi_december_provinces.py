"""Audit December 2026 NDMI inputs at fixed control cells, with optional USGS files."""

import argparse
from datetime import UTC, datetime, timedelta
from hashlib import file_digest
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

from scripts.quality.audit_atlas_autumn_ndmi import CELLS, MIN_SUPPORT, local_arrays
from scripts.quality.audit_atlas_ndmi_availability import (
    conservative_timestamp,
    request_asset_receipts,
)
from scripts.quality.audit_atlas_ndmi_panel import PRODUCT_ID, catalogue
from scripts.quality.audit_izmir_usgs_landsat import (
    BANDS,
    LocalRasters,
    grid_for,
    summarize,
    validate_local_product,
)
from scripts.quality.recheck_mugla_ndmi_available_inputs import (
    PLAN,
    read_landscape,
    require,
    verify_files,
)
from scripts.quality.run_landsat_spatial_compatibility import read_scene, safe_scenes, save
from scripts.quality.verify_mugla_ndmi_december_reference import GEOMETRY_SHA, NEWER, REFERENCE
from scripts.web.serve_forest_planner import ROOT, load
from wildfire_risk_prediction.atlas_monthly_cells import official_scenes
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


def scope_for(reference):
    if reference == REFERENCE:
        return SCOPE
    require(
        reference in [NEWER.replace(day=day) for day in (8, 15, 22, 29)],
        "unsupported_reference",
    )
    return SCOPE | {"Mugla": load(PLAN)["only_grid_id"]}


def output_base(reference):
    if reference == REFERENCE:
        return BASE
    return BASE.with_name(f"atlas_ndmi_dec{reference.day:02}_v1")


def local_usgs_files(item, folder):
    """Only read named bands whose bytes match the official product."""
    name = item["id"]
    require(PRODUCT_ID.fullmatch(name) and name.endswith("_SR"), "invalid_USGS_id")
    product = name.removesuffix("_SR")
    layout = {key: value[0] for key, value in BANDS.items()} | {"MTL.txt": "MTL.txt"}
    paths, checksums = {}, {}
    retained = ROOT / "data/raw/external/landsat_dec08_2026" / product
    for suffix in layout.values():
        filename = f"{product}_{suffix}"
        path = next(
            (
                base / filename
                for base in (folder, folder / product, retained)
                if (base / filename).is_file()
            ),
            None,
        )
        require(path is not None, f"missing_USGS_file:{filename}")
        paths[suffix] = path
    for key, suffix in layout.items():
        with paths[suffix].open("rb") as stream:
            checksums[key] = "1340" + file_digest(stream, "sha512").hexdigest()
        require(
            checksums[key] == item["assets"][key].get("file:checksum"),
            f"USGS_checksum_mismatch:{product}_{suffix}",
        )
    return paths, checksums


def supplement(out, geo, proof, reference, folder):
    """Check all missing scenes and timestamps before using any local rasters."""
    catalogue_data = load(out / "usgs_catalog.json", proof["official_catalogue"]["sha256"])
    paths = {}
    proof["official_supplement"] = {}
    for item in catalogue_data["features"]:
        key = item["id"]
        if key in proof["missing_in_mirror"]:
            files, checksums = local_usgs_files(item, folder)
            paths[key] = files
            proof["official_supplement"][key] = checksums
            proof["selected_scene_timestamps"][key] = item["properties"]["updated"]
    extra = official_scenes(proof, catalogue_data, reference)
    affine, weights = grid_for(geo)
    for key, item in extra.items():
        scene = validate_local_product(
            paths[key], item, key.removesuffix("_SR"), geo, require_full_footprint=False
        )
        scene["id"] = key
        read_scene(scene, geo, affine, weights, LocalRasters(), out)
    return [datetime.fromisoformat(item["properties"]["datetime"]) for item in extra.values()]


def satellite_cell(out, geo, province, http, reference, *, coverage_only=False, landsat_dir=None):
    retained = []
    if reference == REFERENCE:
        retained.append(ROOT / "outputs/cache/atlas_dec1_three_provinces_v1" / province)
    dates = (reference, reference)
    official, official_log = catalogue("usgs", geo, dates, out, retained, local_only=False)
    mirror, mirror_log = catalogue("mirror", geo, dates, out, retained, local_only=False)
    eligible, late = set(), []
    for key, row in official.items():
        processed = datetime.strptime(row["id"].split("_")[4], "%Y%m%d").date()
        if processed < reference.date():
            eligible.add(key)
        else:
            late.append(row["id"])
    missing = sorted(official[key]["id"] for key in eligible - mirror.keys())
    if missing and not coverage_only and landsat_dir is None:
        return {
            "status": "blocked",
            "reason": "pre_reference_USGS_scene_missing_in_mirror",
            "missing_in_mirror": missing,
        }
    eligible.intersection_update(mirror)
    require(eligible, "no_shared_scenes")
    scenes = [
        row
        for row in safe_scenes(load(out / "mirror_catalog.json"), geo, reference)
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
        if stamp is None or stamp >= reference:
            excluded.append(scene["id"])
        else:
            selected.append(scene)
            times[scene["id"]] = stamp.isoformat()
    proof = {
        "missing_in_mirror": missing,
        "official_catalogue": official_log,
        "mirror_catalogue": mirror_log,
        "late_processed_official_scenes": sorted(late),
        "excluded_by_asset_time": sorted(excluded),
        "selected_scene_timestamps": times,
        "asset_heads_sha256": digest(out / "asset_heads.json"),
    }
    acquisitions = [datetime.fromisoformat(row["datetime"]) for row in selected]
    if missing and not coverage_only:
        acquisitions.extend(supplement(out, geo, proof, reference, landsat_dir))
    recent = reference - timedelta(days=30)
    if not any(t >= recent for t in acquisitions):
        return proof | {"status": "empty_pre_reference_30d_window"}
    if selected:
        arrays, weights, _ = local_arrays(geo, selected, http, out)
    proof["raster_cutout_sha256"] = {p.name: digest(p) for p in out.glob("*.npz")}
    if proof.get("official_supplement"):
        dated, weights = retained_satellite_arrays(out, proof, reference, geo)
        fractions = {}
        for key in times:
            with np.load(out / f"{key}.npz", allow_pickle=False) as cutout:
                valid = np.isfinite(cutout["ndvi"]) & np.isfinite(cutout["ndmi"])
            fractions[key] = float(weights[valid].sum() / weights.sum())
        proof["scene_valid_area_fraction"] = fractions
    else:
        dated = list(zip(acquisitions, arrays, strict=True))
    windows, values = summarize(dated, weights, pd.Series(dtype=float), reference=reference)
    return proof | {
        "windows": windows,
        "values": None if values is None else values.to_dict(),
        "status": "ready" if values is not None else "satellite_support_below_0p8",
        "observed_by_utc": datetime.now(UTC).isoformat(),
    }


def satellite(reference=REFERENCE, *, coverage_only=False, landsat_dir=None):
    scope = scope_for(reference)
    require(reference <= datetime.now(UTC), "future_reference")
    if coverage_only:
        require(reference == NEWER, "coverage_diagnostic_dec08_only")
        scope = {key: scope[key] for key in ("Izmir", "Mugla")}
    stamp = datetime.now(UTC)
    out = output_base(reference) / (stamp.strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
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
    for province, grid in scope.items():
        path = out / province
        path.mkdir()
        try:
            result = satellite_cell(
                path,
                cells[grid],
                province,
                http,
                reference,
                coverage_only=coverage_only,
                landsat_dir=landsat_dir,
            )
            if coverage_only and result["status"] == "ready":
                result["status"] = "coverage_only"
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
        out / ("coverage.json" if coverage_only else "satellite.json"),
        {
            "reference_utc": reference.isoformat(),
            "coverage_only": coverage_only,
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


def read_area_zip(path, points, reference=REFERENCE):
    """Read all six variables at every required source pixel without a spatial substitution."""
    cap = 10 * 1024**2
    require(0 < path.stat().st_size <= cap, "CDS_archive_byte_limit")
    timeline = expected_times(reference)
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


def weather_cell(path, grid, reference=REFERENCE):
    weights = native_weights(grid)
    inputs = read_area_zip(path, weights, reference)
    per_pixel = {
        point: summarize_point(hourly, cutoff=reference) for point, hourly in inputs.items()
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
        "last_sample_utc": (reference - timedelta(hours=1)).isoformat(),
        "complete_hours_per_variable_per_pixel": 336,
        "area_support": lead,
        "pixels": [
            {"latitude": lat, "longitude": lon, "area_fraction": weight}
            for (lat, lon), weight in weights.items()
        ],
    }


def retained_satellite_arrays(retained, record, reference, geo):
    """Read verified cutouts and their acquisition dates in a stable order."""
    times = record["selected_scene_timestamps"]
    require(
        times and all(datetime.fromisoformat(x) < reference for x in times.values()),
        "late_satellite_scene",
    )
    require(
        {f"{scene}.npz" for scene in times} == set(record["raster_cutout_sha256"]),
        "satellite_scene_files",
    )
    verify_files(
        retained,
        record["raster_cutout_sha256"]
        | {
            "asset_heads.json": record["asset_heads_sha256"],
            "mirror_catalog.json": record["mirror_catalogue"]["sha256"],
            "usgs_catalog.json": record["official_catalogue"]["sha256"],
        },
    )
    _, weights = grid_for(geo)
    heads = load(retained / "asset_heads.json")
    dated = []
    for row in safe_scenes(load(retained / "mirror_catalog.json"), geo, reference):
        key = row["id"]
        if key not in times:
            continue
        stamp = conservative_timestamp(
            row
            | {
                "catalog_created": row["processing_metadata"]["created"],
                "catalog_updated": row["processing_metadata"]["updated"],
            },
            heads,
        )
        require(stamp == datetime.fromisoformat(times[key]), "satellite_timestamp_changed")
        with np.load(retained / f"{key}.npz", allow_pickle=False) as cutout:
            pair = [cutout["ndvi"], cutout["ndmi"]]
        require(all(a.shape == weights.shape for a in pair), "satellite_cutout_size")
        dated.append((datetime.fromisoformat(row["datetime"]), pair))
    official = official_scenes(record, load(retained / "usgs_catalog.json"), reference)
    for key, item in official.items():
        with np.load(retained / f"{key}.npz", allow_pickle=False) as cutout:
            pair = [cutout["ndvi"], cutout["ndmi"]]
        require(all(a.shape == weights.shape for a in pair), "satellite_cutout_size")
        dated.append((datetime.fromisoformat(item["properties"]["datetime"]), pair))
    require(len(dated) == len(times), "satellite_scene_count")
    return dated, weights


def replay_satellite(retained, record, reference, geo):
    """Recompute both windows from the retained arrays and their dated catalogues."""
    require(
        set(record.get("missing_in_mirror", [])) == set(record.get("official_supplement", {})),
        "incomplete_mirror",
    )
    dated, weights = retained_satellite_arrays(retained, record, reference, geo)
    if record.get("official_supplement"):
        fractions = record["scene_valid_area_fraction"]
        require(
            fractions.keys() == record["selected_scene_timestamps"].keys(), "scene_coverage_keys"
        )
        for key, fraction in fractions.items():
            with np.load(retained / f"{key}.npz", allow_pickle=False) as arrays:
                valid = np.isfinite(arrays["ndvi"]) & np.isfinite(arrays["ndmi"])
            require(
                float(weights[valid].sum() / weights.sum()) == fraction, "scene_coverage_mismatch"
            )
    windows, values = summarize(dated, weights, pd.Series(dtype=float), reference=reference)
    require(
        values is not None and min(x["support"] for x in windows.values()) >= MIN_SUPPORT,
        "satellite_support",
    )
    require(
        windows == record["windows"] and values.to_dict() == record["values"],
        "satellite_summary_mismatch",
    )
    return values.to_dict()


def score(satellite_path, weather_paths, reference=REFERENCE):
    scope = scope_for(reference)
    source = load(satellite_path)
    require(not source.get("coverage_only"), "coverage_only_receipt")
    require(source["reference_utc"] == reference.isoformat(), "satellite_reference_mismatch")
    require(
        {key: row["grid_id"] for key, row in source["results"].items()} == scope,
        "satellite_cell_scope",
    )
    plan = load(PLAN)
    verify_files(ROOT, plan["input_hashes"])
    geometry = load(ROOT / "data/interim/grid_aoi_parts.geojson", GEOMETRY_SHA)
    cells = {
        f["properties"]["grid_id"]: shape(f["geometry"])
        for f in geometry["features"]
        if f["properties"]["grid_id"] in scope.values()
    }
    selection = load(ROOT / plan["model_selection"])
    model_path = ROOT / selection["model"]
    require(selection["features"] == FEATURES, "previous_model_schema_changed")
    model = XGBRegressor(n_jobs=4)
    model.load_model(model_path)
    predictor = DecodedPredictor(model, selection["output_mode"])
    endpoint = scheduled_endpoint(reference)
    start = endpoint - timedelta(days=30)
    now = datetime.now(UTC)
    out = output_base(reference) / (now.strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    out.mkdir(parents=True)
    print(out.relative_to(ROOT), flush=True)
    results = {}
    for province, grid in scope.items():
        record = source["results"][province]
        results[province] = {"grid_id": grid, "status": record["status"]}
        if record["status"] != "ready":
            continue
        package = weather_paths[province]
        if package is None:
            results[province]["status"] = "missing_CDS_package"
            continue
        vegetation = replay_satellite(
            satellite_path.parent / province, record, reference, cells[grid]
        )
        path = out / f"{province}_cds.zip"
        require(0 < package.stat().st_size <= 10 * 1024**2, "CDS_archive_byte_limit")
        copyfile(package, path)
        try:
            weather, weather_proof = weather_cell(path, grid, reference)
        except ValueError as exc:
            results[province] = {"grid_id": grid, "status": "blocked_weather", "reason": str(exc)}
            print(province, "blocked_weather", str(exc), flush=True)
            continue
        values = (
            weather
            | vegetation
            | read_landscape(grid)
            | {"known_endpoint_lead_days": (endpoint - reference).days}
        )
        require(
            set(values) == set(FEATURES) and np.isfinite(list(values.values())).all(),
            "input_schema",
        )
        issue = datetime.now(UTC)
        require(
            reference <= now
            and max(
                datetime.fromisoformat(item["observed_by_utc"]) for item in (record, weather_proof)
            )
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
            "reference_utc": reference.isoformat(),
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
    modes.add_argument("--coverage-only", action="store_true")
    modes.add_argument("--satellite-receipt", type=Path)
    parser.add_argument("--day", type=int, choices=(1, 8, 15, 22, 29), default=1)
    parser.add_argument("--landsat-dir", type=Path, help="Folder containing original USGS files")
    for province in scope_for(NEWER):
        parser.add_argument(f"--weather-{province.lower()}", type=Path)
    args = parser.parse_args()
    if args.landsat_dir and (not args.satellite or not args.landsat_dir.is_dir()):
        parser.error("--landsat-dir requires --satellite and an existing directory")
    reference = REFERENCE.replace(day=args.day)
    if args.satellite or args.coverage_only:
        satellite(reference, coverage_only=args.coverage_only, landsat_dir=args.landsat_dir)
    else:
        weather_paths = {
            province: getattr(args, f"weather_{province.lower()}")
            for province in scope_for(reference)
        }
        if not any(weather_paths.values()):
            parser.error("scoring requires at least one CDS package")
        score(args.satellite_receipt, weather_paths, reference)


if __name__ == "__main__":
    main()
