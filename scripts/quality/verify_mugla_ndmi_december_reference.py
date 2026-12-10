"""Check December 2026 reference readiness and issue one frozen-model Muğla diagnostic."""

import argparse
from datetime import UTC, datetime, timedelta
from pathlib import Path
from shutil import copyfile
from uuid import uuid4

import numpy as np
import pandas as pd
from shapely.geometry import shape
from xgboost import XGBRegressor

from scripts.quality.audit_atlas_ndmi_availability import (
    REPORTS,
    conservative_timestamp,
    request_asset_receipts,
    timestamp,
)
from scripts.quality.audit_atlas_ndmi_panel import PRODUCT_ID, catalogue
from scripts.quality.audit_izmir_usgs_landsat import summarize
from scripts.quality.recheck_mugla_ndmi_available_inputs import (
    PLAN,
    RECEIPT,
    read_landscape,
    require,
    verify_files,
)
from scripts.quality.run_landsat_spatial_compatibility import safe_scenes, save
from scripts.web.serve_forest_planner import ROOT, load
from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.era5_land_arco_point import read_point_zip, summarize_point
from wildfire_risk_prediction.monthly_ndmi_candidate_assessment import DecodedPredictor
from wildfire_risk_prediction.monthly_ndmi_inference import FEATURES, scheduled_endpoint

REFERENCE = datetime(2026, 12, 1, tzinfo=UTC)
NEWER = datetime(2026, 12, 8, tzinfo=UTC)
CDS_FORM_END = datetime(2026, 12, 4, tzinfo=UTC)
PRIOR = REPORTS / "mugla_ndmi_available_recheck_v1/20261210T022200Z_5bd792af"
PRIOR_HASH = "1e548517d9f32f3367a9413422e210297337fbded5c058d4caa36fd11db303e9"
GEOMETRY_SHA = "f589f6027d28ce1911d080763e195062dcaaf4e9567fb4072d14c454bf28a2f9"


def weather_inputs(out, weather_zip, old_weather):
    recent = old_weather["samples"]["recent"]
    old_ref = timestamp(recent["reference_cutoff_utc"])
    require(old_weather["AOI_native_overlap_ratio"] == 1, "weather_grid_support")
    point = {"latitude": old_weather["latitude"], "longitude": old_weather["longitude"]}
    require(
        np.allclose([point["latitude"], point["longitude"]], [37.1, 28.3], rtol=0, atol=1e-8),
        "weather_point_changed",
    )
    require(0 < weather_zip.stat().st_size <= 10 * 1024**2, "weather_file_size")
    local_zip = out / "cds_era5_land.zip"
    copyfile(weather_zip, local_zip)
    hourly, members = read_point_zip(local_zip, cutoff=REFERENCE, **point)
    derived = summarize_point(hourly, cutoff=REFERENCE)
    require(derived["point_values_complete"], "weather_aggregates_incomplete")
    old_path = ROOT / recent["raw"]
    require(digest(old_path) == recent["raw_sha256"], "old_weather_zip_changed")
    old_hourly, _ = read_point_zip(old_path, cutoff=old_ref, **point)
    common = old_hourly.index.intersection(hourly.index)
    require(len(common) == 288, "weather_overlap_changed")
    return derived["values"], {
        "observed_by_utc": datetime.now(UTC).isoformat(),
        "cds_form_latest_date_shown": CDS_FORM_END.date().isoformat(),
        "point": point,
        "hours_per_variable": len(hourly),
        "members": members,
        "zip_sha256": digest(local_zip),
        "zip_bytes": local_zip.stat().st_size,
        "hours_shared_with_previous_zip": len(common),
        "max_absolute_difference_by_variable_in_shared_hours": (
            hourly.loc[common] - old_hourly.loc[common]
        )
        .abs()
        .max()
        .to_dict(),
        "derived": derived,
    }


def vegetation_inputs(out, geom, previous, retained):
    prior = load(PRIOR / "readback.json", PRIOR_HASH)
    old_heads = load(PRIOR / "asset_heads.json", prior["asset_receipt_sha256"])
    base = (ROOT / retained["path"]).parent
    old_source = load(base / "readback.json", retained["sha256"])
    verify_files(base, old_source["artifact_hashes"])
    old_catalog = {row["id"]: row for row in load(base / "catalog.json")}
    official, official_receipt = catalogue(
        "usgs", geom, (REFERENCE, NEWER), out, [], local_only=False
    )
    _, mirror_receipt = catalogue("mirror", geom, (REFERENCE, NEWER), out, [], local_only=False)
    scenes = safe_scenes(load(out / "mirror_catalog.json"), geom, REFERENCE)
    require({row["id"] for row in scenes} == set(old_catalog), "reference_scene_set_changed")
    require(prior["model_sha256"] == previous["model_sha256"], "historical_model_changed")

    official_checks = []
    official_eligible = set()
    for key, row in sorted(official.items()):
        observed = timestamp(row["datetime"])
        if observed >= REFERENCE:
            continue
        processed = datetime.strptime(row["id"].split("_")[4], "%Y%m%d").date()
        if processed < REFERENCE.date():
            official_eligible.add(key)
        official_checks.append(
            {
                "id": row["id"],
                "acquired_utc": row["datetime"],
                "processed_date": processed.isoformat(),
                "processing_date_before_reference": processed < REFERENCE.date(),
            }
        )
    require(
        official_eligible == {PRODUCT_ID.fullmatch(scene_id)[1] for scene_id in old_catalog},
        "usgs_pre_reference_catalogue_differs",
    )
    heads = request_asset_receipts({url for row in scenes for url in row["assets"].values()})
    save(out / "asset_heads.json", heads)
    require(set(heads) == set(old_heads), "asset_set_changed")
    for url, head in heads.items():
        require(
            head.get("status") == 200
            and all(
                head[key] == old_heads[url][key]
                for key in ("etag", "content_length", "storage_last_modified_utc")
            ),
            "previously_verified_asset_changed",
        )

    dated_arrays, selected_times = [], []
    with np.load(base / "weights.npz", allow_pickle=False) as data:
        weights = data["area_m2"]
    for row in scenes:
        old = old_catalog[row["id"]]
        require(row == old, "scene_metadata_changed")
        bound = conservative_timestamp(
            {
                **row,
                "catalog_created": row["processing_metadata"]["created"],
                "catalog_updated": row["processing_metadata"]["updated"],
            },
            heads,
        )
        require(bound is not None and bound < REFERENCE, "scene_not_available_at_reference")
        with np.load(base / f"{row['id']}.npz", allow_pickle=False) as data:
            arrays = [data["ndvi"], data["ndmi"]]
        require(all(array.shape == weights.shape for array in arrays), "satellite_grid_mismatch")
        dated_arrays.append((timestamp(row["datetime"]), arrays))
        selected_times.append({"id": row["id"], "latest_timestamp_utc": bound.isoformat()})

    replay, _ = summarize(dated_arrays, weights, pd.Series(dtype=float), reference=REFERENCE)
    require(min(record["support"] for record in replay.values()) >= 0.8, "satellite_support")
    values = {
        f"vegetation_{days}d_{index}": record[index]
        for days, record in replay.items()
        for index in ("ndvi", "ndmi")
    }
    return values, {
        "observed_by_utc": datetime.now(UTC).isoformat(),
        "windows": replay,
        "selected_scenes": selected_times,
        "asset_receipt_sha256": digest(out / "asset_heads.json"),
        "previous_availability_receipt_sha256": PRIOR_HASH,
        "mirror_catalogue": mirror_receipt,
        "official_catalogue": official_receipt,
        "official_scene_decisions": official_checks,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--weather-zip", required=True, type=Path)
    args = parser.parse_args()
    started = datetime.now(UTC)
    out = (
        REPORTS
        / "mugla_ndmi_december_reference_v1"
        / (started.strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True)
    print(out.relative_to(ROOT), flush=True)
    prior_receipt, plan = load(RECEIPT), load(PLAN)
    verify_files(ROOT, plan["input_hashes"])
    selection = load(ROOT / plan["model_selection"])
    model_path = ROOT / selection["model"]
    require(selection["features"] == FEATURES, "frozen_feature_schema")
    grid = plan["only_grid_id"]
    prior_weather = prior_receipt["artifacts"]["weather_report"]
    old_weather = load(ROOT / prior_weather["path"], prior_weather["sha256"])
    require(old_weather["grid_id"] == grid, "weather_grid_identity")
    weather, weather_proof = weather_inputs(out, args.weather_zip, old_weather)
    geometry = ROOT / "data/interim/grid_aoi_parts.geojson"
    require(digest(geometry) == GEOMETRY_SHA, "grid_geometry_changed")
    (geom,) = (
        shape(row["geometry"])
        for row in load(geometry)["features"]
        if row["properties"]["grid_id"] == grid
    )
    vegetation, satellite = vegetation_inputs(
        out, geom, selection, prior_receipt["artifacts"]["satellite_report"]
    )
    landscape = read_landscape(grid)
    endpoint = scheduled_endpoint(REFERENCE)
    target_start = endpoint - timedelta(days=30)
    values = (
        weather | vegetation | landscape | {"known_endpoint_lead_days": (endpoint - REFERENCE).days}
    )
    require(
        set(values) == set(FEATURES) and np.isfinite(list(values.values())).all(), "input_schema"
    )
    candidate = pd.DataFrame([values], columns=FEATURES)
    model = XGBRegressor(n_jobs=4)
    model.load_model(model_path)
    latest_input = max(timestamp(pack["observed_by_utc"]) for pack in (weather_proof, satellite))
    issued = datetime.now(UTC)
    require(latest_input < issued < endpoint, "input_or_issue_timing")
    result = DecodedPredictor(model, selection["output_mode"]).predict(
        candidate, iteration_range=(0, selection["tree_count"])
    )
    require(result.shape == (1,) and np.isfinite(result).all(), "invalid_prediction")
    value = float(result[0])
    verify_files(ROOT, plan["input_hashes"])
    save(out / "inputs.json", {key: values[key] for key in FEATURES})
    save(
        out / "readback.json",
        {
            "grid_id": grid,
            "reference_cutoff_utc": REFERENCE.isoformat(),
            "issue_utc": issued.isoformat(),
            "latest_input_observed_by_utc": latest_input.isoformat(),
            "target_start_utc": target_start.isoformat(),
            "target_end_utc": endpoint.isoformat(),
            "remaining_target_days_at_issue": (endpoint - issued).total_seconds() / 86400,
            "newer_reference": {
                "cutoff_utc": NEWER.isoformat(),
                "required_last_weather_sample_utc": (NEWER - timedelta(hours=1)).isoformat(),
                "cds_form_latest_date_shown": CDS_FORM_END.date().isoformat(),
                "status": "full_weather_window_not_available",
            },
            "weather": weather_proof,
            "satellite": satellite,
            "inputs_sha256": digest(out / "inputs.json"),
            "model_sha256": digest(model_path),
            "past_30d_ndmi": values["vegetation_30d_ndmi"],
            "predicted_30d_ndmi": value,
            "previous_reference_prediction_ndmi": prior_receipt[
                "experimental_predicted_future_30d_ndmi"
            ],
            "target_observation_used": False,
            "production_admission": False,
        },
    )
    print(f"Muğla {grid}: {value:.8f} NDMI, issued at {issued.isoformat()}", flush=True)


if __name__ == "__main__":
    main()
