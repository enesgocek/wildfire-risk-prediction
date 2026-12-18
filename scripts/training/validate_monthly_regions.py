"""Fixed-parameter province holdouts and paired temporal sensitivity, not model selection."""

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import geopandas as gpd
import numpy as np
import pandas as pd
import xgboost as xgb

from scripts.web.serve_forest_planner import ROOT, load
from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.feature_join import require
from wildfire_risk_prediction.monthly_ndmi_experiments import learning_target, restore_ndmi
from wildfire_risk_prediction.monthly_ndmi_training import validate_role_frame
from wildfire_risk_prediction.observation_expansion import province_support

KEYS = ["grid_id", "issue_cutoff_utc"]
GRID_SHA = "f589f6027d28ce1911d080763e195062dcaaf4e9567fb4072d14c454bf28a2f9"


def read_inputs():
    release = load(ROOT / "configs/monthly_ndmi_release_v1.json")
    root = ROOT / release["dataset_path"]
    manifest = load(root / "manifest.json", release["dataset_manifest_sha256"])
    receipt = load(ROOT / "configs/monthly_ndmi_optimization_receipt_v1.json")
    plan = load(ROOT / receipt["candidate_selection"], receipt["candidate_selection_sha256"])
    previous = ROOT / receipt["post_benchmark_confirmation"]
    result = load(previous, receipt["post_benchmark_confirmation_sha256"])
    saved = previous.parent / "predictions.parquet"
    require(digest(saved) == result["artifact_sha256"][saved.name], "changed_predictions")
    frames = []
    for role, years in (("learning", [2018, 2019, 2020, 2021]), ("separate_assessment", [2023])):
        path = root / f"{role}.parquet"
        require(digest(path) == manifest["artifacts"][path.name]["sha256"], "changed_data")
        frame = pd.read_parquet(path)
        validate_role_frame(
            frame,
            plan["features"],
            plan["target"],
            role,
            years,
            release["primary_counts_by_role"][role],
        )
        frames.append(frame)
    train, test = frames
    test = test.merge(pd.read_parquet(saved), how="left", on=KEYS, validate="one_to_one")
    require(
        test.actual_future_ndmi.eq(test[plan["target"]]).all()
        and test.persistence_ndmi.eq(test.vegetation_30d_ndmi).all()
        and np.isfinite(test.candidate_ndmi).all(),
        "prediction_identity",
    )
    return train, test, plan


def geography():
    parts = ROOT / "data/interim/grid_aoi_parts.geojson"
    require(digest(parts) == GRID_SHA, "changed_grid")
    config = load(ROOT / "configs/observation_expansion_v1.json")
    folder = ROOT / config["boundary_folder"]
    info = load(folder / "readback.json", config["boundary_readback_sha256"])
    borders = folder / "provinces.geojson"
    require(digest(borders) == info["boundary_sha256"], "changed_borders")
    return province_support(gpd.read_file(parts), gpd.read_file(borders))


def holdout(train, test, overlaps, province):
    exclude = overlaps.loc[overlaps.province == province, "grid_id"]
    fit = train[~train.grid_id.isin(exclude)]
    check = test[test.province == province]
    require(
        len(fit) > 0
        and len(check) > 0
        and check.grid_id.isin(exclude).all()
        and not fit.grid_id.isin(check.grid_id).any(),
        "province_leak_or_missing",
    )
    return fit, check


def interval(daily, block, reps=10000):
    """Resample contiguous issue dates jointly across locations and paired methods."""
    n = len(daily)
    require(1 <= block < n and daily.shape[1] == 2, "bad_block")
    starts = np.random.default_rng(42).integers(0, n - block + 1, (reps, (n + block - 1) // block))
    indices = (starts[:, :, None] + np.arange(block)).reshape(reps, -1)[:, :n]
    totals = daily[indices].sum(axis=1)
    require((totals[:, 1] > 0).all(), "empty_reference")
    return np.percentile(100 * (1 - totals[:, 0] / totals[:, 1]), [2.5, 50, 97.5]).tolist()


def metrics(frame, field):
    err = frame[field] - frame.actual_future_ndmi
    base = frame.persistence_ndmi - frame.actual_future_ndmi
    return dict(
        rows=len(frame),
        cells=frame.grid_id.nunique(),
        mae=float(err.abs().mean()),
        baseline_mae=float(base.abs().mean()),
        rmse=float(np.sqrt((err**2).mean())),
        reduction_pct=float(100 * (1 - err.abs().sum() / base.abs().sum())),
    )


def describe(test, field):
    errors = pd.DataFrame(
        {
            "model": (test[field] - test.actual_future_ndmi).abs(),
            "reference": (test.persistence_ndmi - test.actual_future_ndmi).abs(),
        }
    )
    daily = errors.groupby(test.issue_cutoff_utc, sort=True).sum().to_numpy()
    groups = {
        "all": test,
        "forest_ge_50": test[test.forest_fraction >= 0.5],
        "forest_lt_50": test[test.forest_fraction < 0.5],
        "forest_shrub_ge_50": test[test.forest_fraction + test.shrub_fraction >= 0.5],
        "single_province": test[test.single_province],
    }
    groups.update((name, rows) for name, rows in test.groupby("province"))
    groups.update((name, rows) for name, rows in test.groupby(test.issue_cutoff_utc.str[:7]))
    return {
        "scores": {k: metrics(v, field) for k, v in groups.items()},
        "dates": len(daily),
        "date_wins": int((daily[:, 0] < daily[:, 1]).sum()),
        "moving_blocks": {str(k): interval(daily, k) for k in (5, 10)},
    }


def export_comparison(folder):
    """Verify the held-out predictions, then export one row per cell and reference date."""
    pred = folder / "predictions.parquet"
    report = load(folder / "results.json")
    require(digest(pred) == report["prediction_sha256"], "changed_predictions")
    rows = pd.read_parquet(pred)
    dates = pd.to_datetime(rows.issue_cutoff_utc, utc=True)
    require(
        dates.dt.year.eq(2023).all()
        and not rows.duplicated(KEYS).any()
        and not rows.isna().any().any()
        and rows.province.nunique() == 4,
        "comparison_scope",
    )
    for key, column in [("original", "candidate_ndmi"), ("held_out", "held_out_ndmi")]:
        require(metrics(rows, column) == report[key]["scores"]["all"], "comparison_metrics")
    table = pd.DataFrame(
        {
            "İl": rows.province,
            "Hücre": rows.grid_id,
            "Referans tarihi UTC": dates.dt.strftime("%Y-%m-%d"),
            "Tek il içinde": rows.single_province.map({True: "Evet", False: "Hayır"}),
            "Gözlenen NDMI": rows.actual_future_ndmi,
            "Önceki 30 gün NDMI": rows.persistence_ndmi,
            "Asıl model NDMI": rows.candidate_ndmi,
            "İl dışarıda NDMI": rows.held_out_ndmi,
        }
    )
    for name in ("Önceki 30 gün", "Asıl model", "İl dışarıda"):
        table[f"{name} mutlak hata"] = (table[f"{name} NDMI"] - table["Gözlenen NDMI"]).abs()
    out = ROOT / "outputs/presentation" / f"NDMI-2023-{report['prediction_sha256'][:12]}.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    options = dict(sep=";", decimal=",", encoding="utf-8-sig")
    if not out.exists():
        table.to_csv(out, index=False, mode="x", **options)
    reread = pd.read_csv(out, float_precision="round_trip", **options)
    pd.testing.assert_frame_equal(table.reset_index(drop=True), reread, check_exact=True)
    print(out.relative_to(ROOT), reread.shape, digest(out))


def run():
    train, test, plan = read_inputs()
    geo, overlaps = geography()
    by_id = geo.set_index("grid_id")
    test["province"] = test.grid_id.map(by_id.primary_province)
    test["single_province"] = test.grid_id.map(by_id.province_intersection_count) == 1
    require(test.province.notna().all() and test.province.nunique() == 4, "unassigned")
    out = (
        ROOT
        / "outputs/reports/experiments/monthly_regions_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True)
    print(out.relative_to(ROOT), flush=True)
    params = dict(plan["params"], early_stopping_rounds=None, n_estimators=plan["tree_count"])
    report = {
        "params": params,
        "xgboost": xgb.__version__,
        "seen_2023": True,
        "hyperparameters_previously_selected_on_all_provinces_2022": True,
        "shared_cells": len(set(train.grid_id) & set(test.grid_id)),
        "original": describe(test, "candidate_ndmi"),
        "fits": {},
    }
    test["held_out_ndmi"] = np.nan
    fields = plan["features"]
    for province in sorted(test.province.unique()):
        fit, check = holdout(train, test, overlaps, province)
        print(province, len(fit), len(check), flush=True)
        model = xgb.XGBRegressor(**params)
        model.fit(fit[fields], learning_target(fit, plan["target"], plan["output_mode"]))
        test.loc[check.index, "held_out_ndmi"] = restore_ndmi(
            model.predict(check[fields]), check, plan["output_mode"]
        )
        report["fits"][province] = {
            "training_rows": len(fit),
            "training_cells": fit.grid_id.nunique(),
            "excluded_cells": train.grid_id.nunique() - fit.grid_id.nunique(),
        }
    require(np.isfinite(test.held_out_ndmi).all(), "missing_fold")
    report["held_out"] = describe(test, "held_out_ndmi")
    pred = out / "predictions.parquet"
    test[
        KEYS
        + [
            "province",
            "single_province",
            "actual_future_ndmi",
            "persistence_ndmi",
            "candidate_ndmi",
            "held_out_ndmi",
        ]
    ].to_parquet(pred, index=False)
    report["prediction_sha256"] = digest(pred)
    (out / "results.json").write_text(
        json.dumps(report, indent=2, allow_nan=False), encoding="utf8"
    )
    print(report["held_out"]["scores"]["all"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--run", action="store_true")
    action.add_argument("--export", type=Path, help="Completed regional run directory")
    args = parser.parse_args()
    if args.run:
        run()
    else:
        export_comparison(args.export)
