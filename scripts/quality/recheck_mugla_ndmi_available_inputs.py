"""Rebuild the approved one-cell NDMI diagnostic from inputs known before execution."""

import math
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from xgboost import XGBRegressor

from scripts.quality.audit_atlas_ndmi_availability import (
    REPORTS,
    conservative_timestamp,
    request_asset_receipts,
    timestamp,
)
from scripts.quality.audit_izmir_usgs_landsat import summarize
from scripts.quality.run_landsat_spatial_compatibility import ASSETS, save
from scripts.web.serve_forest_planner import ROOT, load
from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.era5_land_arco_point import read_point_zip, summarize_point
from wildfire_risk_prediction.monthly_ndmi_candidate_assessment import DecodedPredictor
from wildfire_risk_prediction.monthly_ndmi_inference import FEATURES, LANDSCAPE, scheduled_endpoint

RECEIPT = ROOT / "configs/monthly_ndmi_current_source_receipt_v1.json"
PLAN = ROOT / "configs/monthly_ndmi_current_diagnostic_v1.json"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def verify_files(root, files):
    for name, identity in files.items():
        require(digest(root / name) == identity, "pinned_artifact_changed")


def read_weather(source, ref, grid):
    data = source["samples"]["recent"]
    observed_by = timestamp(source["created_at_utc"])
    path = ROOT / data["raw"]
    require(digest(path) == data["raw_sha256"], "weather_source_changed")
    require(source["grid_id"] == grid and source["AOI_native_overlap_ratio"] == 1, "weather_grid")
    require(timestamp(data["reference_cutoff_utc"]) == ref, "weather_window_identity")
    hourly, members = read_point_zip(
        path, cutoff=ref, latitude=source["latitude"], longitude=source["longitude"]
    )
    derived = summarize_point(hourly, cutoff=ref)
    require(members == data["members"] and derived == data["summary"], "weather_rebuild_changed")
    last_sample = timestamp(derived["last_sample_utc"])
    require(last_sample < ref < observed_by, "weather_temporal_order")
    return derived["values"], last_sample, observed_by


def read_landscape(grid):
    release = load(ROOT / "configs/monthly_ndmi_release_v1.json")
    base = ROOT / release["dataset_path"]
    manifest = load(base / "manifest.json", release["dataset_manifest_sha256"])
    review = load(ROOT / manifest["review_path"], manifest["review_file_sha256"])
    verify_files(ROOT, review["parts"]["landscape"]["files"])
    table = pq.read_table(
        ROOT / review["component_paths"]["landscape"],
        columns=LANDSCAPE,
        filters=[("grid_id", "=", grid)],
    ).to_pylist()
    require(len(table) == 1, "landscape_cell_identity")
    return table[0]


def read_satellite(base, source, ref, observed_by):
    verify_files(base, source["artifact_hashes"])
    require(timestamp(source["reference_cutoff_utc"]) == ref, "satellite_window_identity")
    catalog = load(base / "catalog.json")
    ids = [row["id"] for row in catalog]
    require(
        ids == source["completed_scene_ids"] and len(ids) == len(set(ids)) == 6, "satellite_scenes"
    )
    with np.load(base / "weights.npz", allow_pickle=False) as data:
        weights = data["area_m2"]
    retained = []
    for row in catalog:
        acquired = timestamp(row["datetime"])
        require(
            ref - timedelta(days=60) <= acquired < ref < observed_by, "satellite_temporal_order"
        )
        require(set(row["assets"]) == set(ASSETS), "satellite_band_set")
        with np.load(base / (row["id"] + ".npz"), allow_pickle=False) as data:
            pair = [data["ndvi"], data["ndmi"]]
        require(all(a.shape == weights.shape for a in pair), "satellite_grid")
        retained.append((acquired, pair))
    summaries, features = summarize(retained, weights, pd.Series(dtype=float), reference=ref)
    require(features is not None, "satellite_support_below_0p8")
    receipts = request_asset_receipts({url for row in catalog for url in row["assets"].values()})
    timestamps = []
    for row in catalog:
        metadata = row["processing_metadata"]
        scene = {
            **row,
            "catalog_created": metadata["created"],
            "catalog_updated": metadata["updated"],
        }
        bound = conservative_timestamp(scene, receipts)
        timestamps.append(
            {
                "scene_id": row["id"],
                "acquired_utc": row["datetime"],
                "current_blob_and_catalog_timestamps_no_later_than_utc": bound.isoformat()
                if bound
                else None,
                "timestamp_precedes_reference": bound is not None and bound < ref,
                "timestamp_precedes_local_observation": bound is not None and bound <= observed_by,
                "exact_local_cutout_observed_by_utc": observed_by.isoformat(),
            }
        )
    return summaries, features.to_dict(), timestamps, receipts


def main():
    receipt, plan = load(RECEIPT), load(PLAN)
    verify_files(ROOT, plan["input_hashes"])
    artifacts = receipt["artifacts"]
    evidence = {
        key: load(ROOT / record["path"], record["sha256"]) for key, record in artifacts.items()
    }
    current, weather = evidence["candidate_audit"], evidence["weather_report"]
    satellite = evidence["satellite_report"]
    grid = current["grid_id"]
    require(grid == satellite["grid_id"] == plan["only_grid_id"], "unapproved_location")
    ref = timestamp(receipt["reference_cutoff_utc"])
    require(timestamp(current["reference_cutoff_utc"]) == ref, "candidate_reference")
    observed_satellite = timestamp(current["created_at_utc"])
    endpoint = scheduled_endpoint(ref)
    require(endpoint == timestamp(receipt["target_endpoint_utc"]), "target_endpoint_changed")
    require(datetime.now(UTC) < endpoint, "target_period_finished")
    summaries, vegetation, scenes, heads = read_satellite(
        (ROOT / artifacts["satellite_report"]["path"]).parent, satellite, ref, observed_satellite
    )
    weather_values, last_weather, observed_weather = read_weather(weather, ref, grid)
    values = weather_values | read_landscape(grid) | vegetation
    values["known_endpoint_lead_days"] = (endpoint - ref).days
    require(
        set(values) == set(FEATURES) and all(math.isfinite(x) for x in values.values()),
        "input_schema",
    )
    candidate = pd.DataFrame([[values[key] for key in FEATURES]], columns=FEATURES)
    previous_candidate = pd.read_parquet(ROOT / plan["candidate_path"], columns=FEATURES)
    require(previous_candidate.shape == (1, 28), "previous_input_shape")
    input_diff = float(np.max(np.abs(candidate.to_numpy() - previous_candidate.to_numpy())))
    require(input_diff <= 1e-12, "reconstructed_inputs_diverged")
    selection = load(ROOT / plan["model_selection"])
    model_path = ROOT / selection["model"]
    require(
        selection["features"] == FEATURES and digest(model_path) == selection["model_sha256"],
        "frozen_model_identity",
    )
    model = XGBRegressor(n_jobs=4)
    model.load_model(model_path)
    issued = datetime.now(UTC)
    all_inputs_observed_by = max(
        observed_weather, observed_satellite, timestamp(selection["frozen_at_utc"])
    )
    require(all_inputs_observed_by < issued < endpoint, "input_unavailable_at_issue")
    prediction = DecodedPredictor(model, selection["output_mode"]).predict(
        candidate, iteration_range=(0, selection["tree_count"])
    )
    value = float(prediction[0])
    require(math.isfinite(value), "nonfinite_prediction")
    output = (
        REPORTS
        / "mugla_ndmi_available_recheck_v1"
        / (issued.strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    save(output / "asset_heads.json", heads)
    save(
        output / "readback.json",
        {
            "grid_id": grid,
            "reference_cutoff_utc": ref.isoformat(),
            "issue_utc": issued.isoformat(),
            "target_start_utc": ref.isoformat(),
            "target_end_utc": endpoint.isoformat(),
            "all_28_inputs_observed_by_utc": all_inputs_observed_by.isoformat(),
            "latest_weather_sample_utc": last_weather.isoformat(),
            "weather_zip_observed_by_utc": observed_weather.isoformat(),
            "weather_known_at_reference_cutoff_verified": False,
            "scenes": scenes,
            "satellite_windows": summaries,
            "asset_receipt_sha256": digest(output / "asset_heads.json"),
            "provider_first_publication_verified": False,
            "max_abs_input_difference_from_frozen_diagnostic": input_diff,
            "model_sha256": selection["model_sha256"],
            "model_prediction_ndmi": value,
            "past_30d_ndmi": vegetation["vegetation_30d_ndmi"],
            "difference_from_previous_diagnostic_ndmi": value
            - receipt["experimental_predicted_future_30d_ndmi"],
            "remaining_target_days_at_issue": (endpoint - issued).total_seconds() / 86400,
            "source_equivalence_accepted": False,
            "production_admission": False,
            "target_observation_used": False,
            "source_receipts": artifacts,
        },
    )
    print(output.relative_to(ROOT))
    print(f"One approved cell, actual issue {issued.isoformat()}, NDMI {value:.8f}.")


if __name__ == "__main__":
    main()
