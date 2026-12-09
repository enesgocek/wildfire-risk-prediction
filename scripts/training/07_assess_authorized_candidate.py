"""Assess an already frozen 2022-selected candidate on the already seen 2023 benchmark."""

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import numpy as np
import pandas as pd
import xgboost as xgb

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.monthly_ndmi_assessment import assess_fixed_model
from wildfire_risk_prediction.monthly_ndmi_candidate_assessment import DecodedPredictor
from wildfire_risk_prediction.monthly_ndmi_training import validate_role_frame
from wildfire_risk_prediction.public_road_archive import write_json

ROOT = Path(__file__).resolve().parents[2]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true")
    if not parser.parse_args().execute:
        print("No scoring performed; --execute uses the frozen candidate selection.")
        return
    selection_path = ROOT / "configs/monthly_ndmi_assistant_selection_v1.json"
    selection = read(selection_path)
    if selection["status"] != "frozen_from_2022_before_new_2023_confirmation":
        raise ValueError("Candidate not frozen before confirmation")
    for key in (
        "authorization_plan",
        "search_summary",
        "model",
        "candidate_result",
        "previous_assessment",
    ):
        if digest(ROOT / selection[key]) != selection[key + "_sha256"]:
            raise ValueError("Frozen selection identity changed: " + key)
    authorization = read(ROOT / selection["authorization_plan"])
    if not authorization["assistant_local_fit_predict_and_score_authorized"]:
        raise ValueError("Explicit assistant execution delegation missing")
    release_path = ROOT / authorization["immutable_release"]
    if digest(release_path) != authorization["immutable_release_sha256"]:
        raise ValueError("Immutable data release changed")
    release = read(release_path)
    dataset = ROOT / release["dataset_path"]
    manifest_path = dataset / "manifest.json"
    if digest(manifest_path) != authorization["dataset_manifest_sha256"]:
        raise ValueError("Manifest changed")
    manifest = read(manifest_path)
    for name in ("columns.json", "separate_assessment.parquet"):
        if digest(dataset / name) != manifest["artifacts"][name]["sha256"]:
            raise ValueError("Accepted assessment data changed")
    columns = read(dataset / "columns.json")
    fields, target = columns["features"], columns["target"]
    if fields != selection["features"] or target != selection["target"]:
        raise ValueError("Candidate predictor contract changed")
    previous = read(ROOT / selection["previous_assessment"])
    if previous["input_sha256"] != manifest["artifacts"]["separate_assessment.parquet"]["sha256"]:
        raise ValueError("Previous benchmark used different rows")
    frame = pd.read_parquet(dataset / "separate_assessment.parquet")
    validate_role_frame(frame, fields, target, "separate_assessment", [2023], 86498)
    model = xgb.XGBRegressor(n_jobs=4, device="cpu")
    model.load_model(ROOT / selection["model"])
    if model.get_booster().feature_names != fields:
        raise ValueError("Saved model feature order changed")
    source_paths = {
        "selection": selection_path,
        "script": Path(__file__),
        "decoder": ROOT / "src/wildfire_risk_prediction/monthly_ndmi_candidate_assessment.py",
        "transforms": ROOT / "src/wildfire_risk_prediction/monthly_ndmi_experiments.py",
        "assessment": ROOT / "src/wildfire_risk_prediction/monthly_ndmi_assessment.py",
        "metrics": ROOT / "src/wildfire_risk_prediction/monthly_ndmi_training.py",
    }
    source_hashes = {name: digest(path) for name, path in source_paths.items()}
    output = (
        ROOT
        / "outputs/reports/experiments/monthly_ndmi_candidate_confirmation_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    write_json(
        output / "started.json",
        {
            "source_hashes": source_hashes,
            "selection": selection,
            "2023_is_already_seen_benchmark": True,
        },
    )
    decoded = DecodedPredictor(model, selection["output_mode"])
    predicted, metrics, monthly = assess_fixed_model(
        decoded, frame, fields, target, selection["tree_count"]
    )
    saved = frame[["grid_id", "issue_cutoff_utc"]].copy()
    saved["actual_future_ndmi"] = frame[target].to_numpy()
    saved["candidate_ndmi"] = predicted
    saved["persistence_ndmi"] = frame.vegetation_30d_ndmi.to_numpy()
    saved.to_parquet(output / "predictions.parquet", index=False)
    pd.DataFrame(monthly).to_csv(output / "by_month.csv", index=False)
    for name, path in source_paths.items():
        if digest(path) != source_hashes[name]:
            raise ValueError("Code changed during confirmation")
    result = {
        "version": "monthly_ndmi_candidate_confirmation_v1",
        "status": "completed_post_benchmark_confirmation_not_new_blind_test",
        "created_at_utc": datetime.now(UTC).isoformat(),
        "execution_operator": "assistant_under_explicit_user_delegation",
        "source_hashes": source_hashes,
        "model_sha256": selection["model_sha256"],
        "output_mode": selection["output_mode"],
        "tree_count": selection["tree_count"],
        "metrics": metrics,
        "by_month": monthly,
        "previous_600_metrics": previous["metrics"]["model"],
        "MAE_reduction_vs_previous_600_percent": 100
        * (1 - metrics["model"]["mae"] / previous["metrics"]["model"]["mae"]),
        "input_sha256": manifest["artifacts"]["separate_assessment.parquet"]["sha256"],
        "dataset_manifest_sha256": digest(manifest_path),
        "model_fitting_performed": False,
        "2023_previously_seen": True,
        "2023_model_selection_performed": False,
        "2025_values_opened": False,
        "live_fire_probability_validation": False,
        "raw_predictions_outside_index_bounds": int(np.sum(np.abs(predicted) > 1)),
        "artifact_sha256": {
            n: digest(output / n) for n in ("predictions.parquet", "by_month.csv", "started.json")
        },
    }
    write_json(output / "result.json", result)
    print(output.relative_to(ROOT))
    print(json.dumps({"metrics": metrics, "previous_600_MAE": previous["metrics"]["model"]["mae"]}))


if __name__ == "__main__":
    main()
