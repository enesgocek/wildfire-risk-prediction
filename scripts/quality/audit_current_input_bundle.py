"""Audit one current candidate and old source-shift diagnostics, no current inference."""

import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from xgboost import XGBRegressor

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.monthly_ndmi_candidate_assessment import DecodedPredictor
from wildfire_risk_prediction.monthly_ndmi_inference import (
    FEATURES,
    LANDSCAPE,
    VEGETATION,
    scheduled_endpoint,
    utc,
)

ROOT = Path(__file__).resolve().parents[2]
WEATHER = ROOT / "outputs/reports/dataset/era5_land_source_audit_v1/20261209T160419Z_e4b011c1"
SATELLITE = ROOT / "outputs/reports/dataset/current_landsat_support_v1/20261209T160631Z_642e36e7"
OLD = ROOT / "outputs/reports/dataset/landsat_manual_continuation_v2/20261208T122339Z_46c06292"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def verify_files(base, mapping):
    for name, expected in mapping.items():
        assert digest(base / name) == expected, "artifact identity changed"


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true")
    if not parser.parse_args().run:
        print("No data or models opened. Use --run for the limited source-shift audit.")
        return
    weather, satellite = load(WEATHER / "readback.json"), load(SATELLITE / "readback.json")
    verify_files(ROOT, weather["input_hashes"])
    verify_files(ROOT, weather["code_hashes"])
    verify_files(WEATHER, weather["artifacts"])
    for sample in weather["samples"].values():
        assert digest(ROOT / sample["raw"]) == sample["raw_sha256"]
    verify_files(ROOT, satellite["input_hashes"])
    verify_files(SATELLITE, satellite["artifact_hashes"])
    assert satellite["status"] == "two_local_window_diagnostics_complete_not_equivalence"
    catalog = load(SATELLITE / "catalog.json")
    cutoff = utc(satellite["reference_cutoff_utc"])
    with np.load(SATELLITE / "weights.npz", allow_pickle=False) as z:
        weights = z["area_m2"]
    area = load(SATELLITE / "grid.json")["AOI_area_m2"]
    for row in satellite["summaries"]:
        selected = [
            s
            for s in catalog
            if utc(s["datetime"]) >= cutoff - pd.DateOffset(days=row["window_days"])
        ]
        stacks = {name: [] for name in ("ndvi", "ndmi")}
        for scene in selected:
            with np.load(SATELLITE / (scene["id"] + ".npz"), allow_pickle=False) as z:
                for name in stacks:
                    assert z[name].shape == weights.shape
                    stacks[name].append(z[name])
        medians = {name: np.nanmedian(np.stack(values), axis=0) for name, values in stacks.items()}
        valid = np.isfinite(medians["ndvi"]) & np.isfinite(medians["ndmi"])
        support = float(np.sum(weights[valid]))
        assert abs(support / area - row["support_to_AOI_ratio"]) < 1e-12
        for name in medians:
            average = float(np.sum(medians[name][valid] * weights[valid]) / support)
            assert abs(average - row[name.upper()]) < 1e-12
    release = load(ROOT / "configs/monthly_ndmi_release_v1.json")
    base = ROOT / release["dataset_path"]
    assert digest(base / "manifest.json") == release["dataset_manifest_sha256"]
    manifest = load(base / "manifest.json")
    review_path = ROOT / manifest["review_path"]
    assert digest(review_path) == manifest["review_file_sha256"]
    review = load(review_path)
    verify_files(ROOT, review["parts"]["landscape"]["files"])
    static = (
        pq.read_table(ROOT / review["component_paths"]["landscape"])
        .to_pandas()
        .set_index("grid_id")
    )
    values = dict(weather["samples"]["recent"]["summary"]["values"])
    values.update({name: float(static.loc[satellite["grid_id"], name]) for name in LANDSCAPE})
    for row in satellite["summaries"]:
        for name in ("ndvi", "ndmi"):
            values[f"vegetation_{row['window_days']}d_{name}"] = row[name.upper()]
    endpoint = scheduled_endpoint(cutoff)
    values["known_endpoint_lead_days"] = (endpoint - cutoff).days
    assert set(values) == set(FEATURES) and np.isfinite(list(values.values())).all()
    candidate = pd.DataFrame([[values[name] for name in FEATURES]], columns=FEATURES)
    # Paired predictions use only already admitted 2022 X; never use a 2023/2025 target.
    assert digest(base / "tuning.parquet") == manifest["artifacts"]["tuning.parquet"]["sha256"]
    old_report = load(OLD / "readback.json")
    assert digest(OLD / "summaries.json") == old_report["artifact_sha256"]["summaries.json"]
    rows = load(OLD / "summaries.json")
    accepted = pq.read_table(
        base / "tuning.parquet", columns=["grid_id", "issue_cutoff_utc"] + FEATURES
    ).to_pandas()
    old_X = accepted[accepted.issue_cutoff_utc.eq("2022-07-01T00:00:00+00:00")].set_index(
        "grid_id", verify_integrity=True
    )
    selection_path = ROOT / "configs/monthly_ndmi_assistant_selection_v1.json"
    selection = load(selection_path)
    assert selection["features"] == FEATURES
    assert digest(ROOT / selection["model"]) == selection["model_sha256"]
    model = XGBRegressor(n_jobs=4)
    model.load_model(ROOT / selection["model"])
    predictor = DecodedPredictor(model, selection["output_mode"])
    paired, skipped = [], []
    for grid in sorted({row["grid_id"] for row in rows}):
        if grid not in old_X.index:
            skipped.append(grid)
            continue
        original = pd.DataFrame([old_X.loc[grid, FEATURES].to_numpy(dtype=float)], columns=FEATURES)
        modified = original.copy()
        for row in [item for item in rows if item["grid_id"] == grid]:
            for name in ("ndvi", "ndmi"):
                feature = f"vegetation_{row['window_days']}d_{name}"
                assert abs(float(original.iloc[0][feature]) - row["old_" + name]) <= 1e-12
                modified.loc[0, feature] = row["local_" + name]
        prediction = predictor.predict(
            pd.concat([original, modified], ignore_index=True),
            iteration_range=(0, selection["tree_count"]),
        )
        paired.append(
            {
                "grid_id": grid,
                "reference_cutoff_utc": "2022-07-01T00:00:00Z",
                "maximum_changed_vegetation_input": float(
                    np.max(
                        np.abs(original[VEGETATION].to_numpy() - modified[VEGETATION].to_numpy())
                    )
                ),
                "original_prediction_ndmi": float(prediction[0]),
                "local_input_prediction_ndmi": float(prediction[1]),
                "prediction_abs_difference": float(abs(prediction[1] - prediction[0])),
            }
        )
    output = (
        ROOT
        / "outputs/reports/dataset/current_input_bundle_audit_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    candidate.to_parquet(output / "candidate_inputs_not_admitted.parquet", index=False)
    report = dict(
        status="candidate_availability_and_limited_2022_shift_diagnostic_only",
        created_at_utc=datetime.now(UTC).isoformat(),
        grid_id=satellite["grid_id"],
        reference_cutoff_utc=cutoff.isoformat(),
        target_window_start_utc=(endpoint - pd.DateOffset(days=30)).isoformat(),
        target_endpoint_utc=endpoint.isoformat(),
        candidate_input_count=28,
        candidate_missing_count=0,
        satellite_median_recomputed=True,
        paired_2022_prediction_shifts=paired,
        excluded_old_grids=skipped,
        source_reports={
            str(p.relative_to(ROOT)): digest(p)
            for p in [
                WEATHER / "readback.json",
                SATELLITE / "readback.json",
                OLD / "summaries.json",
                review_path,
                selection_path,
            ]
        },
        input_schema=FEATURES,
        source_shift_acceptance_threshold_chosen=False,
        current_model_executed=False,
        historical_fixed_model_predict_calls=len(paired),
        new_training=False,
        target_or_future_quality_values_read=False,
        final_2025_values_opened=False,
        source_admission=False,
        production_admission=False,
        producer_sha256=digest(Path(__file__)),
        candidate_sha256=digest(output / "candidate_inputs_not_admitted.parquet"),
    )
    (output / "readback.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    print(output.relative_to(ROOT))
    print(
        "28 finite candidate inputs;", len(paired), "paired 2022 diagnostics; no current prediction"
    )
    print(
        "Prediction shifts:", [(row["grid_id"], row["prediction_abs_difference"]) for row in paired]
    )


if __name__ == "__main__":
    main()
