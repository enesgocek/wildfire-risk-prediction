"""Materialize selected quality flags and roles only; do not join feature/target values."""

import json
import time
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.monthly_ndmi_quality import REASON_BITS, selected_masks
from wildfire_risk_prediction.monthly_ndmi_roles import selected_role
from wildfire_risk_prediction.public_road_archive import write_json

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
VEGETATION = BASE / "monthly_ndmi_components_v1/20261209T001622Z_2e716caf"
ENVIRONMENT = BASE / "monthly_ndmi_environment_v1/20261209T002123Z_bc6d1294"
ROLE_REVIEW = BASE / "monthly_ndmi_role_quality_review_v1/20261209T003608Z_7375875a"
ROLE_AUDIT = BASE / "monthly_ndmi_role_quality_audit_v1/20261209T003731Z_26fed110/readback.json"
POLICY = ROOT / "configs/monthly_ndmi_dataset_protocol_v1.json"


def main():
    begun = time.monotonic()
    if digest(POLICY) != "7247574700b4b89372ce1c9cf29fe6d3750d1f52d8672bfe60d50ddf1aa75d00":
        raise ValueError("Selected research protocol changed")
    if digest(ROLE_AUDIT) != "5c9948a979fb4db67471f99267ab18f71e2d55c7b371389b4b36d66e4c39ca1d":
        raise ValueError("Independent role/count audit changed")
    role_audit = json.loads(ROLE_AUDIT.read_text())
    if digest(ROLE_REVIEW / "readback.json") != role_audit["source_receipt_sha256"]:
        raise ValueError("Role/count source changed")
    prior = json.loads((ROLE_REVIEW / "readback.json").read_text())
    summary_path = ROLE_REVIEW / "quality_profile_role_summary.csv"
    if digest(summary_path) != prior["artifacts"][summary_path.name]:
        raise ValueError("Independently checked counts changed")
    expected = pd.read_csv(summary_path).set_index(["role", "profile"])
    for folder, sha in [
        (VEGETATION, "48d23d4b1c3759c852ba2f3122260a51acce4cf5836306493c7937f45eea80d8"),
        (ENVIRONMENT, "44d267e4379fc96856607d987bcddeb9f9bfa16ae59486ed1f6bbb3fa5e1cd77"),
    ]:
        if digest(folder / "readback.json") != sha:
            raise ValueError("Candidate source receipt changed")
        receipt = json.loads((folder / "readback.json").read_text())
        for name, item in receipt["artifacts"].items():
            if digest(folder / name) != item["sha256"]:
                raise ValueError("Candidate source artifact changed")
    env = json.loads((ENVIRONMENT / "readback.json").read_text())
    static = pd.read_parquet(ENVIRONMENT / "static_context.parquet")
    finite_static = (
        np.isfinite(static[env["static_candidate_feature_columns"]]).all(axis=1).to_numpy()
    )
    xp, yp, wp = [
        pq.ParquetFile(path)
        for path in [
            VEGETATION / "inputs.parquet",
            VEGETATION / "targets.parquet",
            ENVIRONMENT / "past_weather.parquet",
        ]
    ]
    if any(p.num_row_groups != 350 for p in (xp, yp, wp)):
        raise ValueError("Unexpected source date groups")
    output = (
        BASE
        / "monthly_ndmi_selected_quality_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    writer, counts = None, []
    status, failure_class = "started", None
    try:
        for index in range(350):
            if time.monotonic() - begun > 180:
                raise TimeoutError("Selected quality preparation exceeded 180s")
            x, y, w = [p.read_row_group(index).to_pandas() for p in (xp, yp, wp)]
            if x.grid_id.tolist() != static.grid_id.tolist():
                raise ValueError("Static/source scope order mismatch")
            issue = pd.Timestamp(x.issue_cutoff_utc.iloc[0])
            future = pd.Timestamp(y.future_cutoff_utc.iloc[0])
            role = selected_role(issue, future)
            frame = selected_masks(
                x, y, w, finite_static, bool(role["target_within_role_boundary"])
            )
            frame["role"] = role["role"]
            frame["target_within_role_boundary"] = role["target_within_role_boundary"]
            arrow = pa.Table.from_pandas(frame, preserve_index=False)
            if writer is None:
                writer = pq.ParquetWriter(
                    output / "quality.partial.parquet", arrow.schema, compression="zstd"
                )
            writer.write_table(arrow)
            counts.append(
                {
                    "issue_cutoff_utc": issue.isoformat(),
                    "role": role["role"],
                    "rows": len(frame),
                    "target_within_role_boundary": role["target_within_role_boundary"],
                    **{
                        name: int(frame[name].sum())
                        for name in ["main_0p8", "sensitivity_0p5", "sensitivity_0p95"]
                    },
                    "main_overshoot_flagged": int(
                        (frame.main_0p8 & frame.support_ratio_above_one_any).sum()
                    ),
                }
            )
        actual = pd.DataFrame(counts).groupby("role").sum(numeric_only=True)
        for role in actual.index:
            for column, profile in [
                ("main_0p8", "support_0p8_full_weather"),
                ("sensitivity_0p5", "support_0p5_full_weather"),
                ("sensitivity_0p95", "support_0p95_full_weather"),
            ]:
                if actual.loc[role, column] != expected.loc[(role, profile), "candidate_cells"]:
                    raise ValueError("Selected masks differ from independently audited counts")
        status = "selected_roles_and_quality_flags_complete_not_final_merge"
    except (Exception, KeyboardInterrupt) as error:
        status, failure_class = "stopped_without_quality_component_acceptance", type(error).__name__
        raise
    finally:
        if writer is not None:
            writer.close()
        artifacts = {}
        if status.startswith("selected_roles"):
            (output / "quality.partial.parquet").rename(output / "quality.parquet")
            artifacts["quality.parquet"] = digest(output / "quality.parquet")
        write_json(output / "date_counts.json", {"dates": counts})
        artifacts["date_counts.json"] = digest(output / "date_counts.json")
        write_json(
            output / "readback.json",
            {
                "status": status,
                "failure_class": failure_class,
                "created_at_utc": datetime.now(UTC).isoformat(),
                "producer_sha256": digest(Path(__file__)),
                "quality_helper_sha256": digest(
                    ROOT / "src/wildfire_risk_prediction/monthly_ndmi_quality.py"
                ),
                "role_helper_sha256": digest(
                    ROOT / "src/wildfire_risk_prediction/monthly_ndmi_roles.py"
                ),
                "protocol_sha256": digest(POLICY),
                "role_audit_sha256": digest(ROLE_AUDIT),
                "artifacts": artifacts,
                "rows": sum(row["rows"] for row in counts),
                "dates_completed": len(counts),
                "exclusion_reason_bits": REASON_BITS,
                "main_quality_counts_by_role": {
                    role: sum(row["main_0p8"] for row in counts if row["role"] == role)
                    for role in ("learning", "tuning", "separate_assessment")
                },
                "source_components_modified": False,
                "feature_target_values_joined": False,
                "new_model_training_scoring_or_final_merge": False,
                "2024_or_2025_scientific_values_opened": False,
                "elapsed_seconds": time.monotonic() - begun,
            },
        )
        print("Sonuc klasoru:", output.relative_to(ROOT), flush=True)
        print(status, flush=True)


if __name__ == "__main__":
    main()
