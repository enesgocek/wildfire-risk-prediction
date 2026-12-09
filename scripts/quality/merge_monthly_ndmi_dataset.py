"""Assemble the selected retrospective dataset only after an exact final-review approval."""

import argparse
import json
import time
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from wildfire_risk_prediction import monthly_ndmi_final_merge_gate as final_merge_gate
from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.public_road_archive import write_json

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review", required=True, type=Path)
    parser.add_argument("--approval", type=Path)
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()
    review_path = args.review.resolve()
    permitted = ROOT / "outputs/reports/dataset/monthly_ndmi_final_review_v1"
    if not review_path.is_relative_to(permitted.resolve()):
        raise PermissionError("A current monthly final review path is required")
    review = json.loads(review_path.read_text(encoding="utf-8"))
    if args.validate_only:
        final_merge_gate.validate_current_review(review, root=ROOT)
        print("Review files match; no approval or dataset assembly performed.")
        return
    if args.approval is None:
        raise PermissionError("Explicit report-bound user approval file is required before writing")
    approval_path = args.approval.resolve()
    approval_root = ROOT / "outputs/reports/dataset/monthly_ndmi_merge_approval_v1"
    if not approval_path.is_relative_to(approval_root.resolve()):
        raise PermissionError("A recorded explicit-user approval path is required")
    approval = json.loads(approval_path.read_text(encoding="utf-8"))
    final_merge_gate.require_final_merge_approval(review, approval, root=ROOT)
    begun = time.monotonic()
    paths = {name: ROOT / path for name, path in review["component_paths"].items()}
    readers = {
        name: pq.ParquetFile(paths[name])
        for name in ("vegetation", "targets", "weather", "observation")
    }
    static = pd.read_parquet(paths["landscape"]).set_index("grid_id")
    if any(reader.num_row_groups != 350 for reader in readers.values()):
        raise ValueError("Unexpected reviewed partitions")
    output = (
        ROOT
        / "outputs/reports/dataset/monthly_ndmi_dataset_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    writers, totals = {}, {role: 0 for role in ("learning", "tuning", "separate_assessment")}
    all_rows = 0
    status, failure_class = "started", None
    features = review["features"]
    try:
        for index in range(350):
            if time.monotonic() - begun > 300:
                raise TimeoutError("Authorized assembly exceeded local 300s window")
            x, y, w, q = [
                readers[name].read_row_group(index).to_pandas()
                for name in ("vegetation", "targets", "weather", "observation")
            ]
            for frame in (y, w, q):
                if not frame.grid_id.equals(x.grid_id) or not frame.issue_cutoff_utc.equals(
                    x.issue_cutoff_utc
                ):
                    raise ValueError("Reviewed component keys changed")
            cohort = x[["grid_id", "issue_cutoff_utc"]].copy()
            for name in features:
                if name in x:
                    cohort[name] = x[name].to_numpy()
                elif name in w:
                    cohort[name] = w[name].to_numpy()
                elif name in static:
                    cohort[name] = static.loc[x.grid_id, name].to_numpy()
                else:
                    raise ValueError("Missing reviewed primary feature")
            cohort["target_future_30d_ndmi"] = y.candidate_future_30d_ndmi.to_numpy()
            for name in ("future_cutoff_utc", "future_window_start_utc"):
                cohort[name] = y[name].to_numpy()
            for name in (
                "role",
                "main_0p8",
                "sensitivity_0p5",
                "sensitivity_0p95",
                "selected_main_exclusion_bits",
                "support_ratio_above_one_any",
                "target_within_role_boundary",
            ):
                cohort[name] = q[name].to_numpy()
            if (
                not np.isfinite(cohort.loc[cohort.main_0p8, features + ["target_future_30d_ndmi"]])
                .all()
                .all()
            ):
                raise ValueError("Selected primary record contains missing/infinite data")
            frames = {"cohort": cohort}
            for role in totals:
                frames[role] = cohort.loc[cohort.main_0p8 & cohort.role.eq(role)]
                totals[role] += len(frames[role])
            for name, frame in frames.items():
                if frame.empty:
                    continue
                arrow = pa.Table.from_pandas(frame, preserve_index=False)
                if name not in writers:
                    writers[name] = pq.ParquetWriter(
                        output / (name + ".partial.parquet"), arrow.schema, compression="zstd"
                    )
                writers[name].write_table(arrow)
                if name != "cohort":
                    csv = output / (name + ".partial.csv")
                    frame.to_csv(csv, mode="a", header=not csv.exists(), index=False)
            all_rows += len(cohort)
        if (
            all_rows != review["counts"]["cohort_rows"]
            or totals != review["counts"]["main_by_role"]
        ):
            raise ValueError("Assembly counts differ from the approved review")
        final_merge_gate.require_final_merge_approval(review, approval, root=ROOT)
        status = "assembled_awaiting_independent_readback_not_ready_for_training"
    except (Exception, KeyboardInterrupt) as error:
        status, failure_class = "stopped_without_dataset_acceptance", type(error).__name__
        raise
    finally:
        for writer in writers.values():
            writer.close()
        artifacts = {}
        if status.startswith("assembled_"):
            for path in output.glob("*.partial.*"):
                path.rename(path.with_name(path.name.replace(".partial", "")))
            write_json(
                output / "columns.json",
                {
                    "features": features,
                    "target": "target_future_30d_ndmi",
                    "keys": ["grid_id", "issue_cutoff_utc"],
                    "future_quality_and_metadata_are_not_predictors": True,
                },
            )
            for path in output.iterdir():
                if path.is_file():
                    artifacts[path.name] = {"sha256": digest(path), "bytes": path.stat().st_size}
        write_json(
            output / "manifest.json",
            {
                "status": status,
                "failure_class": failure_class,
                "created_at_utc": datetime.now(UTC).isoformat(),
                "producer_sha256": digest(Path(__file__)),
                "review_path": str(review_path.relative_to(ROOT)),
                "review_file_sha256": digest(review_path),
                "review_sha256": final_merge_gate.review_digest(review),
                "approval_path": str(approval_path.relative_to(ROOT)),
                "approval_sha256": digest(approval_path),
                "cohort_rows": all_rows,
                "primary_counts_by_role": totals,
                "artifacts": artifacts,
                "new_model_training_or_scoring": False,
                "2025_final_values_opened": False,
                "ready_for_user_manual_training": False,
                "elapsed_seconds": time.monotonic() - begun,
            },
        )
        print("Sonuc klasoru:", output.relative_to(ROOT), flush=True)
        print(status, flush=True)


if __name__ == "__main__":
    main()
