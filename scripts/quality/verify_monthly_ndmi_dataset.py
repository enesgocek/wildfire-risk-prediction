"""Independent full source/CSV/Parquet readback after an explicitly approved merge."""

import argparse
import json
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.final_merge_gate import review_digest
from wildfire_risk_prediction.monthly_ndmi_readback import compare_csv_parquet
from wildfire_risk_prediction.public_road_archive import write_json

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", required=True, type=Path)
    args = parser.parse_args()
    dataset = args.dataset.resolve()
    if dataset.parent != (BASE / "monthly_ndmi_dataset_v1").resolve():
        raise ValueError("An approved monthly dataset folder is required")
    begun = time.monotonic()
    manifest_path = dataset / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    if manifest["status"] != "assembled_awaiting_independent_readback_not_ready_for_training":
        raise ValueError("Assembly did not finish in the expected stage")
    review_path, approval_path = ROOT / manifest["review_path"], ROOT / manifest["approval_path"]
    if (
        digest(review_path) != manifest["review_file_sha256"]
        or digest(approval_path) != manifest["approval_sha256"]
    ):
        raise ValueError("Review/approval file identity changed")
    review, approval = [json.loads(path.read_text()) for path in (review_path, approval_path)]
    if (
        review_digest(review) != manifest["review_sha256"]
        or review_digest(review)
        != "a01487b446c9801c7f7dfba2e81b35adaaa5e0e87bf61517df9e6f77e1f12378"
        or approval["review_sha256"] != review_digest(review)
        or approval["decision"] != "approve_final_merge"
        or approval["approved_by"] != "user"
        or approval["source"] != "explicit_user_message"
        or datetime.fromisoformat(approval["approved_at_utc"]).utcoffset() != timedelta(0)
    ):
        raise ValueError("Exact explicit-user approval was not recorded")
    # Recheck current reviewed component/code bytes. Original raw-source ledger
    # traversal already ran both before and after the authorized assembler.
    bound = dict(review["bindings"])
    for part in review["parts"].values():
        bound[part["manifest_path"]] = part["manifest_sha256"]
        bound.update(part["files"])
    for name, sha in bound.items():
        if digest(ROOT / name) != sha:
            raise ValueError("Reviewed component/code changed since approval")
    if manifest["producer_sha256"] != bound["scripts/quality/merge_monthly_ndmi_dataset.py"]:
        raise ValueError("Assembler code identity mismatch")
    expected_artifacts = {"cohort.parquet", "columns.json"} | {
        role + extension
        for role in ("learning", "tuning", "separate_assessment")
        for extension in (".parquet", ".csv")
    }
    if set(manifest["artifacts"]) != expected_artifacts:
        raise ValueError("Dataset artifact set is incomplete")
    for name, item in manifest["artifacts"].items():
        path = dataset / name
        if digest(path) != item["sha256"] or path.stat().st_size != item["bytes"]:
            raise ValueError("Assembled artifact differs from immutable manifest")
    columns = json.loads((dataset / "columns.json").read_text())
    features, target = columns["features"], columns["target"]
    if features != review["features"] or len(features) != 28 or target != "target_future_30d_ndmi":
        raise ValueError("Primary feature/target whitelist changed")
    paths = {name: ROOT / path for name, path in review["component_paths"].items()}
    sources = {
        name: pq.ParquetFile(paths[name])
        for name in ("vegetation", "weather", "targets", "observation")
    }
    static = pd.read_parquet(paths["landscape"]).set_index("grid_id")
    cohort = pq.ParquetFile(dataset / "cohort.parquet")
    splits = {
        role: pq.ParquetFile(dataset / (role + ".parquet"))
        for role in manifest["primary_counts_by_role"]
    }
    if cohort.num_row_groups != 350 or any(p.num_row_groups != 350 for p in sources.values()):
        raise ValueError("Unexpected cohort/source date partition count")
    positions = dict.fromkeys(splits, 0)
    totals = dict.fromkeys(splits, 0)
    rows, values, missing, crossing, overshoot = 0, 0, 0, 0, 0
    seen_dates = set()
    model_weather = json.loads((paths["weather"].parent / "readback.json").read_text())[
        "weather_feature_columns"
    ]
    static_fields = json.loads((paths["landscape"].parent / "readback.json").read_text())[
        "static_candidate_feature_columns"
    ]
    vegetation_fields = [name for name in features if name.startswith("vegetation_")]
    for index in range(350):
        if time.monotonic() - begun > 300:
            raise TimeoutError("Independent full readback exceeded 300s")
        actual = cohort.read_row_group(index).to_pandas()
        x, w, y, q = [
            sources[name].read_row_group(index).to_pandas()
            for name in ("vegetation", "weather", "targets", "observation")
        ]
        issue = pd.Timestamp(actual.issue_cutoff_utc.iloc[0])
        if issue in seen_dates or issue.year not in range(2018, 2024):
            raise ValueError("Repeated or out-of-period cohort date")
        seen_dates.add(issue)
        if len(actual) != 2889 or not actual.grid_id.is_unique:
            raise ValueError("Incomplete/repeated cohort cell keys")
        for source in (x, w, y, q):
            pd.testing.assert_frame_equal(actual[columns["keys"]], source[columns["keys"]])
        expected = pd.concat(
            [
                w[model_weather].reset_index(drop=True),
                static.loc[x.grid_id, static_fields].reset_index(drop=True),
                x[vegetation_fields + ["known_endpoint_lead_days"]].reset_index(drop=True),
            ],
            axis=1,
        )
        np.testing.assert_allclose(
            actual[features], expected[features], rtol=0, atol=0, equal_nan=True
        )
        np.testing.assert_allclose(
            actual[target], y.candidate_future_30d_ndmi, rtol=0, atol=0, equal_nan=True
        )
        for name in ("future_cutoff_utc", "future_window_start_utc"):
            pd.testing.assert_series_equal(actual[name], y[name])
        qa_names = [
            "role",
            "main_0p8",
            "sensitivity_0p5",
            "sensitivity_0p95",
            "selected_main_exclusion_bits",
            "support_ratio_above_one_any",
            "target_within_role_boundary",
        ]
        pd.testing.assert_frame_equal(actual[qa_names], q[qa_names])
        expected_role = (
            "learning"
            if issue.year < 2022
            else "tuning"
            if issue.year == 2022
            else "separate_assessment"
        )
        boundary = pd.Timestamp(
            {"learning": "2022-01-01", "tuning": "2023-01-01", "separate_assessment": "2024-01-01"}[
                expected_role
            ],
            tz="UTC",
        )
        future = pd.to_datetime(actual.future_cutoff_utc, utc=True)
        start = pd.to_datetime(actual.future_window_start_utc, utc=True)
        if (
            not actual.role.eq(expected_role).all()
            or not start.ge(issue).all()
            or not (future - start).eq(timedelta(days=30)).all()
            or not future.loc[actual.main_0p8].le(boundary).all()
        ):
            raise ValueError("Assembled time/role or nonoverlap contract failed")
        primary = actual.loc[actual.main_0p8]
        if not np.isfinite(primary[features + [target]]).all().all():
            raise ValueError("Primary row has missing/infinite feature or target")
        if not primary[target].between(-1 - 1e-7, 1 + 1e-7).all():
            raise ValueError("Primary target outside index bounds")
        if not primary.empty:
            separate = splits[expected_role].read_row_group(positions[expected_role]).to_pandas()
            pd.testing.assert_frame_equal(
                primary.reset_index(drop=True), separate.reset_index(drop=True), check_exact=True
            )
            positions[expected_role] += 1
            totals[expected_role] += len(primary)
        rows += len(actual)
        values += len(actual) * (len(features) + 1)
        missing += int(actual[target].isna().sum())
        crossing += int((~actual.target_within_role_boundary).sum())
        overshoot += int((actual.main_0p8 & actual.support_ratio_above_one_any).sum())
        if (index + 1) % 100 == 0:
            print("Bagimsiz kaynak geri okumasi:", index + 1, "/ 350 tarih", flush=True)
    if rows != review["counts"]["cohort_rows"] or totals != review["counts"]["main_by_role"]:
        raise ValueError("Independent full count differs from approved review")
    if any(positions[role] != splits[role].num_row_groups for role in splits):
        raise ValueError("Split Parquet has unaccounted row groups")
    parity = {}
    for role in splits:
        parity[role] = compare_csv_parquet(dataset / (role + ".csv"), dataset / (role + ".parquet"))
        if parity[role]["rows_compared"] != totals[role]:
            raise ValueError("CSV/Parquet split count differs")
        print("CSV/Parquet dogrulandi:", role, totals[role], flush=True)
    output = (
        BASE
        / "monthly_ndmi_dataset_audit_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    report = {
        "status": "ready_for_user_manual_training_retrospective_monthly_NDMI",
        "ready_for_user_manual_training": True,
        "created_at_utc": datetime.now(UTC).isoformat(),
        "dataset_path": str(dataset.relative_to(ROOT)),
        "dataset_manifest_sha256": digest(manifest_path),
        "review_sha256": review_digest(review),
        "approval_sha256": digest(approval_path),
        "producer_sha256": digest(Path(__file__)),
        "csv_readback_helper_sha256": digest(
            ROOT / "src/wildfire_risk_prediction/monthly_ndmi_readback.py"
        ),
        "cohort_rows_checked": rows,
        "source_feature_and_target_values_compared": values,
        "primary_counts_by_role": totals,
        "primary_feature_count": len(features),
        "all_350_date_keys_unique_and_2889_cells_per_date": True,
        "missing_target_rows_preserved": missing,
        "role_boundary_rows_preserved_but_excluded": crossing,
        "main_support_overshoot_rows_preserved_and_flagged": overshoot,
        "csv_parquet_parity": parity,
        "original_assembly_stage_status_preserved": manifest["status"],
        "original_assembly_manifest_was_not_rewritten": True,
        "live_product_or_actual_fire_probability_validated": False,
        "new_model_training_or_scoring": False,
        "2025_final_values_opened": False,
        "elapsed_seconds": time.monotonic() - begun,
    }
    write_json(output / "readback.json", report)
    print("Sonuc klasoru:", output.relative_to(ROOT), flush=True)
    print(report["status"], flush=True)


if __name__ == "__main__":
    main()
