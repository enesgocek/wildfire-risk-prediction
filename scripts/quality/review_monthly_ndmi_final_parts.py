"""Fresh five-part review for explicit user approval; never assemble or train."""

import json
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from wildfire_risk_prediction import monthly_ndmi_final_merge_gate as final_merge_gate
from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.public_road_archive import write_json

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
VEGETATION = BASE / "monthly_ndmi_components_v1/20261209T001622Z_2e716caf"
ENVIRONMENT = BASE / "monthly_ndmi_environment_v1/20261209T002123Z_bc6d1294"
QUALITY = BASE / "monthly_ndmi_selected_quality_v1/20261209T004126Z_7012d9e1"
PROTOCOL = ROOT / "configs/monthly_ndmi_dataset_protocol_v1.json"


def relative(path):
    return path.relative_to(ROOT).as_posix()


def main():
    begun = time.monotonic()
    if digest(PROTOCOL) != "7247574700b4b89372ce1c9cf29fe6d3750d1f52d8672bfe60d50ddf1aa75d00":
        raise ValueError("Selected protocol changed")
    folders = {
        "vegetation": VEGETATION,
        "targets": VEGETATION,
        "weather": ENVIRONMENT,
        "landscape": ENVIRONMENT,
        "observation": QUALITY,
    }
    manifests = {}
    pinned = {
        VEGETATION: "48d23d4b1c3759c852ba2f3122260a51acce4cf5836306493c7937f45eea80d8",
        ENVIRONMENT: "44d267e4379fc96856607d987bcddeb9f9bfa16ae59486ed1f6bbb3fa5e1cd77",
        QUALITY: "16f955dbf6b8abda011fd70af5e89a109722843c25633116cd36b2e0ba767202",
    }
    bindings = {}
    for folder, sha in pinned.items():
        if digest(folder / "readback.json") != sha:
            raise ValueError("A current component receipt differs")
        receipt = json.loads((folder / "readback.json").read_text())
        manifests[folder] = receipt
        for name, item in receipt["artifacts"].items():
            expected = item if isinstance(item, str) else item["sha256"]
            path = folder / name
            if digest(path) != expected:
                raise ValueError("A current component artifact differs")
            bindings[relative(path)] = expected
    paths = {
        "vegetation": VEGETATION / "inputs.parquet",
        "targets": VEGETATION / "targets.parquet",
        "weather": ENVIRONMENT / "past_weather.parquet",
        "landscape": ENVIRONMENT / "static_context.parquet",
        "observation": QUALITY / "quality.parquet",
    }
    static = pd.read_parquet(paths["landscape"])
    env = manifests[ENVIRONMENT]
    static_fields = env["static_candidate_feature_columns"]
    ids = static.grid_id.tolist()
    if len(ids) != 2889 or len(set(ids)) != len(ids):
        raise ValueError("Unique current static/cohort keys required")
    static_values = static[static_fields].to_numpy()
    static_finite = np.isfinite(static_values).all(axis=1)
    readers = {
        name: pq.ParquetFile(paths[name])
        for name in ("vegetation", "targets", "weather", "observation")
    }
    if any(reader.num_row_groups != 350 for reader in readers.values()):
        raise ValueError("Current date-group counts differ")
    totals = {role: 0 for role in ("learning", "tuning", "separate_assessment")}
    sensitivities = {
        label: dict.fromkeys(totals, 0) for label in ("sensitivity_0p5", "sensitivity_0p95")
    }
    rows, missing_targets, boundary_rows, main_overshoot = 0, 0, 0, 0
    dates, numeric_main_values = set(), 0
    samples = []
    for index in range(350):
        if time.monotonic() - begun > 180:
            raise TimeoutError("Final current-part row review exceeded 180s")
        x, y, w, q = [
            readers[name].read_row_group(index).to_pandas()
            for name in ("vegetation", "targets", "weather", "observation")
        ]
        issue = pd.Timestamp(x.issue_cutoff_utc.iloc[0])
        future = pd.Timestamp(y.future_cutoff_utc.iloc[0])
        if (
            issue in dates
            or issue.year not in range(2018, 2024)
            or future.year not in range(2018, 2024)
        ):
            raise ValueError("Repeated or closed-year scientific values")
        dates.add(issue)
        for frame in (x, y, w, q):
            if (
                frame.grid_id.tolist() != ids
                or not frame.issue_cutoff_utc.eq(issue.isoformat()).all()
            ):
                raise ValueError("Final component key/time mismatch")
        if not y.future_cutoff_utc.eq(future.isoformat()).all():
            raise ValueError("Future target endpoint mismatch")
        if not y.future_window_start_utc.eq((future - timedelta(days=30)).isoformat()).all():
            raise ValueError("Future target interval mismatch")
        if (future - issue).days not in (30, 31, 32, 35, 36) or future - timedelta(days=30) < issue:
            raise ValueError("Future target overlaps historical inputs")
        role = (
            "learning"
            if issue.year <= 2021
            else "tuning"
            if issue.year == 2022
            else "separate_assessment"
        )
        boundary = pd.Timestamp(
            {"learning": "2022-01-01", "tuning": "2023-01-01", "separate_assessment": "2024-01-01"}[
                role
            ],
            tz="UTC",
        )
        within = future <= boundary
        if not q.role.eq(role).all() or not q.target_within_role_boundary.eq(within).all():
            raise ValueError("Selected chronological roles changed")
        if q.training_execution_authorized.any():
            raise ValueError("Unexpected model execution authorization")
        if not x.known_endpoint_lead_days.eq((future - issue).days).all():
            raise ValueError("Known horizon metadata differs")
        current_fields = [
            f"vegetation_{d}d_{field}" for d in (30, 60) for field in ("ndvi", "ndmi")
        ]
        for days in (30, 60):
            times = pd.to_datetime(
                x[f"vegetation_{days}d_batch_latest_acquisition_utc"].replace("", None),
                utc=True,
                format="ISO8601",
            )
            if not (
                (times.ge(issue - timedelta(days=days)) & times.lt(issue)) | times.isna()
            ).all():
                raise ValueError("Input image outside strict past interval")
        if (
            not pd.to_datetime(w.source_last_timestamp_utc, utc=True)
            .eq(issue - timedelta(hours=1))
            .all()
        ):
            raise ValueError("Weather last time is not strict past")
        if not x[current_fields].stack().between(-1 - 1e-7, 1 + 1e-7).all():
            raise ValueError("Current vegetation index outside bounds")
        observed = np.isfinite(y.candidate_future_30d_ndmi)
        if (
            not observed.eq(y.target_observed).all()
            or not y.candidate_future_30d_ndmi.dropna().between(-1 - 1e-7, 1 + 1e-7).all()
        ):
            raise ValueError("Future observed index/missingness bounds failed")
        finite = (
            np.isfinite(x[current_fields + ["known_endpoint_lead_days"]]).all(axis=1)
            & np.isfinite(w[env["weather_feature_columns"]]).all(axis=1)
            & static_finite
        )
        support = [
            x.vegetation_30d_support_to_aoi_ratio,
            x.vegetation_60d_support_to_aoi_ratio,
            y.target_support_to_aoi_ratio,
        ]
        base = finite & observed & w.weather_primary_eligible & within
        for threshold, name in [
            (0.5, "sensitivity_0p5"),
            (0.8, "main_0p8"),
            (0.95, "sensitivity_0p95"),
        ]:
            actual = (
                base
                & support[0].ge(threshold)
                & support[1].ge(threshold)
                & support[2].ge(threshold)
            )
            if not actual.eq(q[name]).all():
                raise ValueError("Independent selected quality mask differs")
            if name == "main_0p8":
                totals[role] += int(actual.sum())
                numeric_main_values += int(actual.sum()) * 28
            else:
                sensitivities[name][role] += int(actual.sum())
        expected_bits = (
            np.full(len(q), 0 if within else 1, dtype=np.uint16)
            | ((~finite).to_numpy(dtype=np.uint16) * 2)
            | ((~observed).to_numpy(dtype=np.uint16) * 4)
            | ((~w.weather_primary_eligible).to_numpy(dtype=np.uint16) * 8)
            | (
                (~(support[0].ge(0.8) & support[1].ge(0.8) & support[2].ge(0.8))).to_numpy(
                    dtype=np.uint16
                )
                * 16
            )
        )
        if not np.array_equal(q.selected_main_exclusion_bits.to_numpy(), expected_bits):
            raise ValueError("Independent exclusion reasons differ")
        overshoot = support[0].gt(1 + 1e-7) | support[1].gt(1 + 1e-7) | support[2].gt(1 + 1e-7)
        if not overshoot.eq(q.support_ratio_above_one_any).all():
            raise ValueError("Support overshoot was lost or clipped")
        rows += len(q)
        missing_targets += int((~observed).sum())
        boundary_rows += 0 if within else len(q)
        main_overshoot += int((overshoot & q.main_0p8).sum())
        if index in (0, 100, 200, 300, 349):
            samples.append(q.iloc[:3].copy())
    if rows != 1011150 or totals != {
        "learning": 357962,
        "tuning": 86655,
        "separate_assessment": 86498,
    }:
        raise ValueError("Selected final review totals differ from accepted choices")
    code_files = [
        Path(__file__),
        ROOT / "scripts/quality/merge_monthly_ndmi_dataset.py",
        ROOT / "src/wildfire_risk_prediction/monthly_ndmi_final_merge_gate.py",
        ROOT / "src/wildfire_risk_prediction/final_merge_gate.py",
        ROOT / "src/wildfire_risk_prediction/landscape.py",
        ROOT / "src/wildfire_risk_prediction/weather_policy.py",
        ROOT / "src/wildfire_risk_prediction/core_transfer.py",
        ROOT / "src/wildfire_risk_prediction/public_road_archive.py",
        PROTOCOL,
        ROOT / "configs/monthly_ndmi_split_direction_v1.json",
        ROOT / "configs/monthly_ndmi_preparation_v1.json",
    ]
    for folder, pairs in [
        (
            VEGETATION,
            [
                ("producer_sha256", "scripts/quality/prepare_monthly_ndmi_components.py"),
                ("helper_sha256", "src/wildfire_risk_prediction/monthly_ndmi_components.py"),
            ],
        ),
        (ENVIRONMENT, [("producer_sha256", "scripts/quality/prepare_monthly_ndmi_environment.py")]),
        (
            QUALITY,
            [
                ("producer_sha256", "scripts/quality/prepare_monthly_ndmi_selected_quality.py"),
                ("quality_helper_sha256", "src/wildfire_risk_prediction/monthly_ndmi_quality.py"),
                ("role_helper_sha256", "src/wildfire_risk_prediction/monthly_ndmi_roles.py"),
            ],
        ),
    ]:
        for field, name in pairs:
            if digest(ROOT / name) != manifests[folder][field]:
                raise ValueError("Hash-bound producer/helper changed")
            code_files.append(ROOT / name)
    for path in code_files:
        bindings[relative(path)] = digest(path)
    vegetation_pins = (
        BASE / "full_vegetation_source_audit_v1/20261208T235815Z_3fe7713f/source_pins.jsonl"
    )
    if (
        digest(vegetation_pins)
        != "e48b0e8db0c5692a6029d22d62940ff5808c481239f3d49926cefb753c132264"
    ):
        raise ValueError("Original full vegetation source ledger changed")
    environment_pins = ENVIRONMENT / "source_pins.json"
    for path in (vegetation_pins, environment_pins):
        bindings[relative(path)] = digest(path)
    parts = {
        name: {
            "status": "passed",
            "manifest_path": relative(folder / "readback.json"),
            "manifest_sha256": digest(folder / "readback.json"),
            "files": {relative(paths[name]): digest(paths[name])},
        }
        for name, folder in folders.items()
    }
    review_id = "MNDMI-" + datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8]
    review = {
        "version": "monthly_ndmi_final_review_v1",
        "review_id": review_id,
        "created_at_utc": datetime.now(UTC).isoformat(),
        "task": final_merge_gate.TASK,
        "split": final_merge_gate.SPLIT,
        "status": "all_parts_final_review_passed",
        "scientific_protocol_status": "accepted_retrospective_monthly_protocol",
        "independent_scientific_or_actual_fire_validation": False,
        "final_test_accessed": False,
        "features": final_merge_gate.feature_columns(),
        "quality_rule": "support_0p8_full_weather_with_finite_28_features",
        "parts": parts,
        "bindings": bindings,
        "source_ledgers": [
            {"path": relative(vegetation_pins), "format": "jsonl_path_sha256"},
            {"path": relative(environment_pins), "format": "json_path_sha256_mapping"},
        ],
        "component_paths": {name: relative(path) for name, path in paths.items()},
        "counts": {
            "cohort_rows": rows,
            "main_by_role": totals,
            "main_total": sum(totals.values()),
            "sensitivity_by_role": sensitivities,
            "missing_target_rows_retained": missing_targets,
            "role_boundary_rows_retained_but_excluded": boundary_rows,
            "main_rows_with_support_overshoot_flag": main_overshoot,
        },
        "review_checks": {
            "all_component_rows_checked": True,
            "date_groups_checked": len(dates),
            "finite_main_feature_values_checked": numeric_main_values,
            "independent_all_selected_masks_and_exclusion_bits_checked": True,
        },
        "acceptance_scope": "retrospective_monthly_index_only_not_operational_fire_risk",
        "historical_or_live_input_availability_proven": False,
        "2023_values_seen_for_technical_QA_not_previously_unopened_test": True,
        "new_model_fit_scoring_or_final_merge": False,
        "explicit_user_final_merge_approval_received": False,
    }
    final_merge_gate.validate_current_review(review, root=ROOT)
    output = BASE / "monthly_ndmi_final_review_v1" / review_id
    output.mkdir(parents=True, exist_ok=False)
    pd.concat(samples, ignore_index=True).to_csv(
        output / "quality_inspection_sample.csv", index=False
    )
    write_json(output / "review.json", review)
    write_json(
        output / "readback.json",
        {
            "review_id": review_id,
            "review_sha256": final_merge_gate.review_digest(review),
            "review_file_sha256": digest(output / "review.json"),
            "status": "final_review_complete_waiting_explicit_user_merge_approval",
            "elapsed_seconds": time.monotonic() - begun,
            "new_model_fit_scoring_or_final_merge": False,
        },
    )
    print("Sonuc klasoru:", output.relative_to(ROOT), flush=True)
    print("Review ID:", review_id, flush=True)
    print("final_review_complete_waiting_explicit_user_merge_approval", flush=True)


if __name__ == "__main__":
    main()
