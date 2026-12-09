"""Stream separate retrospective input/target candidate components, never final merge."""

import hashlib
import io
import json
import time
from datetime import UTC, datetime
from functools import lru_cache
from pathlib import Path
from uuid import uuid4

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.monthly_ndmi_components import pair_tables
from wildfire_risk_prediction.public_road_archive import write_json

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
FULL = BASE / "full_vegetation_source_audit_v1/20261208T235815Z_3fe7713f"
CALENDAR = BASE / "vegetation_future_calendar_audit_v1/20261209T000425Z_675fe1ba/readback.json"
SUPPORT = BASE / "vegetation_support_bounds_v1/20261209T000708Z_492582c9/readback.json"
POLICY = ROOT / "configs/monthly_ndmi_preparation_v1.json"
SCOPE = BASE / "water_scope_v1/20261014T185242Z_f2e469bd/grid_water_scope.csv"


def main():
    begun = time.monotonic()
    if digest(POLICY) != "6f095c70f251bf43c7d9bd6b38488608bb9f77f412e3aaed0ee97c237ee65ca6":
        raise ValueError("Monthly preparation decision/contract changed")
    policy = json.loads(POLICY.read_text(encoding="utf-8"))
    sources = {
        "source_audit_receipt_sha256": FULL / "readback.json",
        "calendar_audit_receipt_sha256": CALENDAR,
        "support_audit_receipt_sha256": SUPPORT,
    }
    if any(digest(path) != policy[name] for name, path in sources.items()):
        raise ValueError("An admitted preparation receipt changed")
    if digest(SCOPE) != "5ab988c0b59a51a92763187359bb84588929f95926d827d6e5d177a8aa329946":
        raise ValueError("Spatial scope changed")
    source_receipt = json.loads((FULL / "readback.json").read_text())
    if digest(FULL / "source_pins.jsonl") != source_receipt["source_pins_sha256"]:
        raise ValueError("Source identity ledger changed")
    pins = {
        item["path"].replace("\\", "/"): item["sha256"]
        for item in map(json.loads, (FULL / "source_pins.jsonl").read_text().splitlines())
    }
    calendar_path = FULL / "future_calendar_proposal.parquet"
    if digest(calendar_path) != source_receipt["artifacts"][calendar_path.name]:
        raise ValueError("Fixed calendar changed")
    calendar = pd.read_parquet(calendar_path)
    scope = pd.read_csv(SCOPE)
    kept = sorted(scope.loc[scope.water_scope_included, "grid_id"])
    if len(calendar) != 350 or len(kept) != 2889:
        raise ValueError("Preparation cohort changed")
    source_checks = {}

    @lru_cache(maxsize=16)
    def read_snapshot(stamp):
        cutoff = pd.Timestamp(stamp)
        if cutoff.year not in policy["source_years"]:
            raise ValueError("Validation/final scientific values are closed here")
        path = (
            ROOT
            / "data/interim/vegetation/full_grid_v1"
            / (cutoff.strftime("%Y-%m-%d") + "_b64")
            / "snapshots.csv"
        )
        relative = path.relative_to(ROOT).as_posix()
        raw = path.read_bytes()
        sha = hashlib.sha256(raw).hexdigest()
        if sha != pins[relative]:
            raise ValueError("Snapshot source table changed")
        source_checks[relative] = sha
        return pd.read_csv(io.BytesIO(raw))

    output = (
        BASE
        / "monthly_ndmi_components_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    writers, schemas = {}, {}
    partitions = []
    samples = {"inputs": [], "targets": []}
    status, failure_class = "started", None
    try:
        for ordinal, row in enumerate(calendar.itertuples(index=False), start=1):
            if time.monotonic() - begun > policy["local_limits"]["max_seconds"]:
                raise TimeoutError("Local component preparation window exhausted")
            current = read_snapshot(row.issue_cutoff)
            future = read_snapshot(row.future_cutoff)
            inputs, targets = pair_tables(
                current, future, kept, row.issue_cutoff, row.future_cutoff
            )
            good_inputs = (
                inputs.vegetation_30d_ndmi.notna()
                & inputs.vegetation_60d_ndmi.notna()
                & inputs.vegetation_30d_support_to_aoi_ratio.gt(0)
                & inputs.vegetation_60d_support_to_aoi_ratio.gt(0)
            )
            paired = good_inputs & targets.target_observed
            if int(paired.sum()) != row.input_future_support_positive_cells:
                raise ValueError("Candidate row count differs from audited calendar")
            if int(targets.target_observed.sum()) != row.future_finite_NDMI_positive_support_cells:
                raise ValueError("Future observation count differs from audited calendar")
            for name, frame in [("inputs", inputs), ("targets", targets)]:
                if frame.duplicated(["grid_id", "issue_cutoff_utc"]).any():
                    raise ValueError("Duplicate component key")
                arrow = pa.Table.from_pandas(frame, preserve_index=False)
                if name not in writers:
                    schemas[name] = arrow.schema
                    writers[name] = pq.ParquetWriter(
                        output / (name + ".partial.parquet"), arrow.schema, compression="zstd"
                    )
                if arrow.schema != schemas[name]:
                    raise ValueError("Component schema changed across dates")
                writers[name].write_table(arrow)
                if ordinal in {1, 59, 118, 178, 237, 296, 350}:
                    indices = np.linspace(0, len(frame) - 1, 4, dtype=int)
                    samples[name].append(frame.iloc[indices])
            partitions.append(
                {
                    "issue_cutoff_utc": row.issue_cutoff,
                    "future_cutoff_utc": row.future_cutoff,
                    "input_rows": len(inputs),
                    "target_rows": len(targets),
                    "observed_targets": int(targets.target_observed.sum()),
                    "missing_targets": int((~targets.target_observed).sum()),
                    "two_input_indices_and_target_observed": int(paired.sum()),
                    "input_any_index_missing": int(inputs.input_missing_any_index.sum()),
                    "input_support_above_one": int(inputs.input_support_ratio_above_one_any.sum()),
                    "target_support_above_one": int(targets.target_support_ratio_above_one.sum()),
                    "crosses_calendar_year": bool(targets.crosses_calendar_year.iloc[0]),
                }
            )
            if ordinal % 50 == 0:
                print("Ayri aday parcalari:", ordinal, "/ 350 tarih", flush=True)
        status = "separate_candidate_components_complete_not_final_training_dataset"
    except (Exception, KeyboardInterrupt) as error:
        status, failure_class = "stopped_without_component_acceptance", type(error).__name__
        raise
    finally:
        for writer in writers.values():
            writer.close()
        artifacts = {}
        if status.startswith("separate_candidate"):
            for name in ("inputs", "targets"):
                (output / (name + ".partial.parquet")).rename(output / (name + ".parquet"))
                sample = pd.concat(samples[name], ignore_index=True)
                sample.to_csv(output / (name + "_sample.csv"), index=False)
                for filename in (name + ".parquet", name + "_sample.csv"):
                    artifacts[filename] = {
                        "sha256": digest(output / filename),
                        "bytes": (output / filename).stat().st_size,
                    }
        write_json(output / "partitions.json", {"partitions": partitions})
        write_json(output / "source_tables.json", source_checks)
        receipt = {
            "status": status,
            "failure_class": failure_class,
            "created_at_utc": datetime.now(UTC).isoformat(),
            "producer_sha256": digest(Path(__file__)),
            "helper_sha256": digest(
                ROOT / "src/wildfire_risk_prediction/monthly_ndmi_components.py"
            ),
            "policy_sha256": digest(POLICY),
            "source_receipts": {name: digest(path) for name, path in sources.items()},
            "partitions_sha256": digest(output / "partitions.json"),
            "source_tables_sha256": digest(output / "source_tables.json"),
            "source_tables_read": len(source_checks),
            "completed_dates": len(partitions),
            "totals": {
                name: sum(row[name] for row in partitions)
                for name in (
                    "input_rows",
                    "target_rows",
                    "observed_targets",
                    "missing_targets",
                    "two_input_indices_and_target_observed",
                    "input_any_index_missing",
                    "input_support_above_one",
                    "target_support_above_one",
                )
            },
            "artifacts": artifacts,
            "future_observation_quality_in_inputs": False,
            "future_observed_weather_in_inputs": False,
            "input_and_target_components_joined": False,
            "new_fire_Y_or_negative_labels_assigned": False,
            "new_continuous_index_target_candidates_prepared": status.startswith(
                "separate_candidate"
            ),
            "eligible_for_training": False,
            "new_training_scoring_or_final_merge": False,
            "2024_or_2025_scientific_values_opened": False,
            "elapsed_seconds": time.monotonic() - begun,
        }
        write_json(output / "readback.json", receipt)
        print("Sonuc klasoru:", output.relative_to(ROOT), flush=True)
        print(status, flush=True)


if __name__ == "__main__":
    main()
