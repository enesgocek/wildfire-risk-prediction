"""Locally execute the explicitly delegated, bounded 2022-only model search."""

import argparse
import json
import platform
import sys
from datetime import UTC, datetime
from pathlib import Path
from time import monotonic
from uuid import uuid4

import numpy as np
import pandas as pd
import xgboost as xgb

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.monthly_ndmi_experiments import (
    feature_subset,
    internal_time_frames,
    learning_target,
    restore_ndmi,
    seasonal_reference,
)
from wildfire_risk_prediction.monthly_ndmi_training import regression_errors, validate_role_frame
from wildfire_risk_prediction.public_road_archive import write_json

ROOT = Path(__file__).resolve().parents[2]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


class Deadline(xgb.callback.TrainingCallback):
    def __init__(self, stop_at):
        self.stop_at, self.stopped = stop_at, False

    def after_iteration(self, model, epoch, evals_log):
        self.stopped = monotonic() >= self.stop_at
        return self.stopped


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true")
    if not parser.parse_args().execute:
        print("Authorized experiment plan only; use --execute to run locally.")
        return
    plan_path = ROOT / "configs/monthly_ndmi_assistant_training_v1.json"
    plan = read(plan_path)
    if not plan["assistant_local_fit_predict_and_score_authorized"]:
        raise ValueError("Explicit execution delegation missing")
    release_path = ROOT / plan["immutable_release"]
    if digest(release_path) != plan["immutable_release_sha256"]:
        raise ValueError("Original data release changed")
    release = read(release_path)
    dataset = ROOT / release["dataset_path"]
    manifest_path = dataset / "manifest.json"
    if digest(manifest_path) != plan["dataset_manifest_sha256"]:
        raise ValueError("Dataset manifest changed")
    manifest = read(manifest_path)
    for name in ("columns.json", "learning.parquet", "tuning.parquet"):
        if digest(dataset / name) != manifest["artifacts"][name]["sha256"]:
            raise ValueError("Accepted dataset bytes changed")
    columns = read(dataset / "columns.json")
    features, target = columns["features"], columns["target"]
    if len(features) != 28 or target != release["target"]:
        raise ValueError("Original 28-feature contract changed")
    learning = pd.read_parquet(dataset / "learning.parquet")
    tuning = pd.read_parquet(dataset / "tuning.parquet")
    for role, frame, years in (
        ("learning", learning, plan["learning_years"]),
        ("tuning", tuning, plan["selection_years"]),
    ):
        validate_role_frame(
            frame, features, target, role, years, release["primary_counts_by_role"][role]
        )
    output = (
        ROOT
        / "outputs/reports/experiments/monthly_ndmi_assistant_search_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    sources = {
        "plan": plan_path,
        "release": release_path,
        "script": Path(__file__),
        "experiment_helper": ROOT / "src/wildfire_risk_prediction/monthly_ndmi_experiments.py",
        "metrics_helper": ROOT / "src/wildfire_risk_prediction/monthly_ndmi_training.py",
    }
    source_hashes = {key: digest(path) for key, path in sources.items()}
    runs = []
    summary = {
        "version": "monthly_ndmi_assistant_search_v1",
        "status": "running",
        "execution_operator": "assistant_under_explicit_user_delegation",
        "created_at_utc": datetime.now(UTC).isoformat(),
        "source_hashes": source_hashes,
        "dataset_manifest_sha256": digest(manifest_path),
        "features": features,
        "target": target,
        "learning_rows": len(learning),
        "tuning_rows": len(tuning),
        "runs": runs,
        "2023_values_opened_by_this_search": False,
        "2023_benchmark_already_seen": True,
        "2025_values_opened": False,
        "live_fire_probability_validation": False,
        "global_optimal_model_claimed": False,
        "versions": {
            "python": platform.python_version(),
            "xgboost": xgb.__version__,
            "pandas": pd.__version__,
            "numpy": np.__version__,
        },
    }
    write_json(output / "started.json", dict(summary, plan=plan))
    print("Search output:", output.relative_to(ROOT), flush=True)
    started = monotonic()
    stop_at = started + plan["max_fit_predict_seconds"]

    # Both simple references are evaluated on the same untouched 2022 row keys.
    seasonal, fallback = seasonal_reference(learning, tuning, target)
    summary["references"] = {
        "persistence": regression_errors(tuning[target], tuning.vegetation_30d_ndmi),
        "seasonal_learning_only": dict(regression_errors(tuning[target], seasonal), **fallback),
    }
    control_selection = read(ROOT / "configs/monthly_ndmi_frozen_selection_v1.json")
    control_path = ROOT / control_selection["selected_result"]
    if digest(control_path) != control_selection["selected_result_sha256"]:
        raise ValueError("Original 600-tree control result changed")
    control = read(control_path)
    summary["existing_600_control"] = {
        "metrics": control["metrics"],
        "result_path": str(control_path.relative_to(ROOT)),
        "result_sha256": digest(control_path),
    }
    reference_frame = tuning[["grid_id", "issue_cutoff_utc"]].copy()
    reference_frame["target"] = tuning[target].to_numpy()
    reference_frame["persistence"] = tuning.vegetation_30d_ndmi.to_numpy()
    reference_frame["seasonal"] = seasonal
    reference_frame.to_parquet(output / "reference_predictions.parquet", index=False)

    def run_trial(
        name, train, evaluation, fields, mode, params, *, diagnostic=False, fixed_trees=None
    ):
        if len(runs) >= plan["max_model_fits"] or monotonic() > stop_at - 15:
            return None
        destination = output / name
        destination.mkdir(exist_ok=False)
        deadline = Deadline(stop_at)
        actual_params = dict(params)
        if fixed_trees is not None:
            actual_params.update(n_estimators=fixed_trees, early_stopping_rounds=None)
        model = xgb.XGBRegressor(**actual_params, callbacks=[deadline])
        print("Training", name, "features", len(fields), "rows", len(train), flush=True)
        tick = monotonic()
        model.fit(
            train[fields],
            learning_target(train, target, mode),
            eval_set=[(evaluation[fields], learning_target(evaluation, target, mode))],
            verbose=False,
        )
        tree_count = (
            (model.best_iteration + 1)
            if fixed_trees is None
            else model.get_booster().num_boosted_rounds()
        )
        predicted = restore_ndmi(
            model.predict(evaluation[fields], iteration_range=(0, tree_count)), evaluation, mode
        )
        metrics = regression_errors(evaluation[target], predicted)
        model.save_model(destination / "model.ubj")
        predictions = evaluation[["grid_id", "issue_cutoff_utc"]].copy()
        predictions["actual_future_ndmi"] = evaluation[target].to_numpy()
        predictions["predicted_ndmi"] = predicted
        predictions.to_parquet(destination / "predictions.parquet", index=False)
        write_json(destination / "learning_curve.json", model.evals_result())
        entry = {
            "name": name,
            "status": "time_budget_truncated" if deadline.stopped else "completed",
            "selection_eligible": not diagnostic and not deadline.stopped,
            "diagnostic_only": diagnostic,
            "output_mode": mode,
            "features": fields,
            "params": actual_params,
            "tree_count": tree_count,
            "learning_rows": len(train),
            "evaluation_rows": len(evaluation),
            "metrics": metrics,
            "fit_predict_save_seconds": monotonic() - tick,
            "predictions_outside_index_bounds": int(np.sum(np.abs(predicted) > 1)),
            "prediction_clipping": False,
            "artifacts_sha256": {
                n: digest(destination / n)
                for n in ("model.ubj", "predictions.parquet", "learning_curve.json")
            },
        }
        write_json(destination / "result.json", entry)
        runs.append(entry)
        write_json(output / "progress.json", summary)
        print("Completed", name, "MAE", round(metrics["mae"], 7), "trees", tree_count, flush=True)
        return entry

    try:
        for mode in plan["output_modes"]:
            for profile in plan["profiles"]:
                params = dict(
                    plan["base_params"], **{k: v for k, v in profile.items() if k != "name"}
                )
                run_trial(f"{mode}_{profile['name']}", learning, tuning, features, mode, params)
        eligible = [r for r in runs if r["selection_eligible"]]
        if not eligible:
            raise ValueError("No complete candidate available")
        best = min(eligible, key=lambda r: (r["metrics"]["mae"], r["tree_count"]))
        summary["best_new_candidate"] = best["name"]
        summary["improves_existing_600_on_2022"] = (
            best["metrics"]["mae"] < control["metrics"]["mae"]
        )
        summary["selected_2022_approach"] = (
            best["name"] if summary["improves_existing_600_on_2022"] else "existing_600_control"
        )
        # Diagnostic feature removals are never retroactively added to the candidate ranking.
        for kind in ("without_weather", "vegetation_and_lead_only"):
            run_trial(
                "diagnostic_" + kind,
                learning,
                tuning,
                feature_subset(features, kind),
                best["output_mode"],
                best["params"],
                diagnostic=True,
            )
        earlier, year2021 = internal_time_frames(learning)
        internal = run_trial(
            "diagnostic_internal_2021",
            earlier,
            year2021,
            features,
            best["output_mode"],
            best["params"],
            diagnostic=True,
            fixed_trees=best["tree_count"],
        )
        if internal:
            seasonal2021, counts = seasonal_reference(earlier, year2021, target)
            summary["internal_2021_references"] = {
                "persistence": regression_errors(year2021[target], year2021.vegetation_30d_ndmi),
                "seasonal": dict(regression_errors(year2021[target], seasonal2021), **counts),
                "note": "exploratory_historical_check_not_new_blind_holdout",
            }
        summary["status"] = (
            "completed_bounded_comparison"
            if len(runs) == 11 and all(r["status"] == "completed" for r in runs)
            else "completed_with_budget_limits"
        )
    except Exception as exc:
        summary.update(
            status="stopped_preserving_partial_results",
            error_type=type(exc).__name__,
            error_message=str(exc),
        )
        raise
    finally:
        summary["elapsed_seconds"] = monotonic() - started
        for key, path in sources.items():
            if digest(path) != source_hashes[key]:
                summary["status"] = "invalid_source_changed_during_execution"
        summary["reference_predictions_sha256"] = digest(output / "reference_predictions.parquet")
        write_json(output / "summary.json", summary)
        print("Summary:", output.relative_to(ROOT), summary["status"], flush=True)


if __name__ == "__main__":
    main()
