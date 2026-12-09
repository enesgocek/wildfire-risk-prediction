"""Read back the delegated search; no model fitting or inference."""

import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import numpy as np
import pandas as pd

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.public_road_archive import write_json

ROOT = Path(__file__).resolve().parents[2]
SEARCH = (
    ROOT / "outputs/reports/experiments/monthly_ndmi_assistant_search_v1/20261209T144120Z_435d1954"
)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    summary = read(SEARCH / "summary.json")
    if summary["status"] != "completed_bounded_comparison" or len(summary["runs"]) != 11:
        raise ValueError("Search did not complete the declared plan")
    paths = {
        "plan": ROOT / "configs/monthly_ndmi_assistant_training_v1.json",
        "release": ROOT / "configs/monthly_ndmi_release_v1.json",
        "script": ROOT / "scripts/training/06_run_authorized_experiments.py",
        "experiment_helper": ROOT / "src/wildfire_risk_prediction/monthly_ndmi_experiments.py",
        "metrics_helper": ROOT / "src/wildfire_risk_prediction/monthly_ndmi_training.py",
    }
    for key, path in paths.items():
        if digest(path) != summary["source_hashes"][key]:
            raise ValueError("Source changed: " + key)
    plan, release = read(paths["plan"]), read(paths["release"])
    if summary["elapsed_seconds"] > plan["max_fit_predict_seconds"]:
        raise ValueError("Recorded execution exceeded its experiment budget")
    dataset = ROOT / release["dataset_path"]
    manifest = read(dataset / "manifest.json")
    if digest(dataset / "manifest.json") != summary["dataset_manifest_sha256"]:
        raise ValueError("Dataset manifest changed")
    target = summary["target"]
    for name in ("learning.parquet", "tuning.parquet"):
        if digest(dataset / name) != manifest["artifacts"][name]["sha256"]:
            raise ValueError("Data changed")
    fields = ["grid_id", "issue_cutoff_utc", target]
    tuning = pd.read_parquet(dataset / "tuning.parquet", columns=fields)
    learning = pd.read_parquet(dataset / "learning.parquet", columns=fields + ["future_cutoff_utc"])
    year2021 = learning.loc[pd.to_datetime(learning.issue_cutoff_utc, utc=True).dt.year == 2021]
    checked = []
    for run in summary["runs"]:
        directory = SEARCH / run["name"]
        if read(directory / "result.json") != run:
            raise ValueError("Trial ledger mismatch")
        for name, expected in run["artifacts_sha256"].items():
            if digest(directory / name) != expected:
                raise ValueError("Trial artifact changed")
        predictions = pd.read_parquet(directory / "predictions.parquet")
        source = year2021 if run["name"] == "diagnostic_internal_2021" else tuning
        pd.testing.assert_frame_equal(
            predictions[fields[:2]].reset_index(drop=True),
            source[fields[:2]].reset_index(drop=True),
        )
        np.testing.assert_array_equal(
            predictions.actual_future_ndmi.to_numpy(), source[target].to_numpy()
        )
        error = predictions.predicted_ndmi.to_numpy() - source[target].to_numpy()
        if not np.isfinite(error).all():
            raise ValueError("Invalid prediction errors")
        mae = float(np.mean(np.abs(error)))
        rmse = float(np.sqrt(np.mean(error**2)))
        if not np.isclose(mae, run["metrics"]["mae"], atol=1e-14, rtol=1e-12) or not np.isclose(
            rmse, run["metrics"]["rmse"], atol=1e-14, rtol=1e-12
        ):
            raise ValueError("Independent error arithmetic mismatch")
        checked.append({"name": run["name"], "rows": len(predictions), "mae": mae, "rmse": rmse})
    eligible = [r for r in summary["runs"] if r["selection_eligible"]]
    best = min(eligible, key=lambda r: (r["metrics"]["mae"], r["tree_count"]))
    if best["name"] != summary["best_new_candidate"]:
        raise ValueError("Candidate selection mismatch")
    if digest(SEARCH / "reference_predictions.parquet") != summary["reference_predictions_sha256"]:
        raise ValueError("Reference prediction identity mismatch")
    output = (
        ROOT
        / "outputs/reports/experiments/monthly_ndmi_assistant_search_audit_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    record = {
        "status": "passed_local_source_key_target_and_error_readback",
        "search_summary_sha256": digest(SEARCH / "summary.json"),
        "producer_sha256": digest(Path(__file__)),
        "checked_runs": checked,
        "best_candidate": best["name"],
        "fit_or_predict_performed": False,
        "saved_errors_recomputed_under_execution_delegation": True,
        "2023_or_2025_values_opened": False,
    }
    write_json(output / "readback.json", record)
    print(output.relative_to(ROOT))
    print(record["status"], "trials", len(checked))


if __name__ == "__main__":
    main()
