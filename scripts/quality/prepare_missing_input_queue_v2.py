"""Group missing inputs without inventing snapshot identities from null metadata."""

import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import pandas as pd

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
SOURCE = BASE / "research_assembly_review_v1/20261207T171802Z_ddc70e99"
RECEIPT_SHA = "0e4cb3c9c767faf05599fd0ec20f9ea1eb06cc4809f9bcf409694704f0bf723b"
KEYS = ["grid_id", "prediction_timestamp_utc"]


def main():
    assert digest(SOURCE / "readback.json") == RECEIPT_SHA
    receipt = json.loads((SOURCE / "readback.json").read_bytes())
    names = ["research_review.parquet", "weather_review.json", "vegetation_review.json"]
    for name in names:
        assert digest(SOURCE / name) == receipt["artifact_sha256"][name]
    frame = pd.read_parquet(SOURCE / "research_review.parquet")
    weather = json.loads((SOURCE / "weather_review.json").read_bytes())
    vegetation = json.loads((SOURCE / "vegetation_review.json").read_bytes())
    dates = pd.to_datetime(frame.prediction_timestamp_utc, utc=True)
    assert len(frame) == 44082 and dates.dt.year.between(2018, 2022).all()
    assert not frame.duplicated(KEYS).any()
    assert frame.target.isna().all() and frame.accepted_L_membership.isna().all()
    assert frame.daily_observation_status.eq("unknown").all()
    assert frame.negative_label_permitted.eq(False).all()
    weather_missing = frame[weather["feature_columns"]].isna().any(axis=1)
    vegetation_missing = frame[vegetation["feature_columns"]].isna().any(axis=1)
    incomplete = weather_missing | vegetation_missing
    assert incomplete.equals(frame.missing_feature_count.gt(0))
    assert int(weather_missing.sum()) == weather["rows_with_missing"]
    assert int(vegetation_missing.sum()) == vegetation["rows_with_missing"]
    days = frame.loc[incomplete, KEYS + ["missing_feature_count"]].copy()
    days["weather_missing"] = weather_missing[incomplete]
    days["vegetation_missing"] = vegetation_missing[incomplete]
    days["review_action"] = "inspect_source_support_do_not_impute_or_relabel"
    missing_weather = frame.loc[
        weather_missing,
        KEYS
        + ["weather_min_valid_area_fraction", "weather_missing_any", "weather_primary_eligible"],
    ]
    weather_cells = (
        missing_weather.groupby("grid_id", sort=True)
        .agg(
            affected_research_days=("prediction_timestamp_utc", "size"),
            first_affected_day=("prediction_timestamp_utc", "min"),
            last_affected_day=("prediction_timestamp_utc", "max"),
            minimum_recorded_valid_area=("weather_min_valid_area_fraction", "min"),
            maximum_recorded_valid_area=("weather_min_valid_area_fraction", "max"),
        )
        .reset_index()
    )
    weather_cells["action"] = "review_recorded_zero_or_partial_support_not_transfer_error_proof"
    windows = []
    window_counts = {}
    for length in (30, 60):
        prefix = f"vegetation_{length}d_"
        cols = [prefix + "ndvi_median_mean", prefix + "ndmi_median_mean"]
        mask = frame[cols].isna().any(axis=1)
        grouping = ["grid_id", prefix + "snapshot_cutoff_utc", prefix + "snapshot_manifest_sha256"]
        part = frame.loc[
            mask, grouping + ["prediction_timestamp_utc", prefix + "vegetation_present"]
        ].copy()
        assert part[prefix + "vegetation_present"].eq(False).all()
        # Absent metadata across years must not masquerade as one source snapshot.
        known = (
            part[prefix + "snapshot_cutoff_utc"].notna()
            & part[prefix + "snapshot_manifest_sha256"].notna()
        )
        part["planning_month_when_snapshot_unknown"] = (
            pd.to_datetime(part.prediction_timestamp_utc, utc=True)
            .dt.strftime("%Y-%m")
            .where(~known, "")
        )
        grouping.append("planning_month_when_snapshot_unknown")
        groups = (
            part.groupby(grouping, dropna=False, sort=True)
            .agg(
                affected_research_days=("prediction_timestamp_utc", "size"),
                first_affected_day=("prediction_timestamp_utc", "min"),
                last_affected_day=("prediction_timestamp_utc", "max"),
            )
            .reset_index()
            .rename(
                columns={
                    prefix + "snapshot_cutoff_utc": "snapshot_cutoff_utc",
                    prefix + "snapshot_manifest_sha256": "snapshot_manifest_sha256",
                }
            )
        )
        groups["window_days"] = length
        groups["queue_group_basis"] = groups.planning_month_when_snapshot_unknown.apply(
            lambda month: (
                "cell_month_planning_bin_not_source_snapshot"
                if month
                else "recorded_snapshot_identity"
            )
        )
        groups["action"] = "snapshot_reports_absent_physical_reason_unverified"
        assert int(groups.affected_research_days.sum()) == int(mask.sum())
        windows.append(groups)
        window_counts[str(length)] = dict(
            missing_day_windows=int(mask.sum()),
            planning_groups=len(groups),
            missing_snapshot_identity_rows=int((~known).sum()),
        )
    window_queue = pd.concat(windows, ignore_index=True)
    out = (
        BASE
        / "missing_input_queue_v2"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True)
    tables = {
        "missing_research_days.csv": days,
        "weather_cells.csv": weather_cells,
        "vegetation_windows.csv": window_queue,
    }
    for name, table in tables.items():
        table.to_csv(out / name, index=False)
        restored = pd.read_csv(out / name)
        assert len(restored) == len(table) and restored.columns.tolist() == table.columns.tolist()
    # Independently recompute group counts from source rows as Python key sets.
    weather_keys = set(frame.loc[weather_missing, KEYS].itertuples(index=False, name=None))
    read_days = pd.read_csv(out / "missing_research_days.csv")
    queued_keys = set(
        read_days.loc[read_days.weather_missing, KEYS].itertuples(index=False, name=None)
    )
    assert weather_keys == queued_keys
    assert int(weather_cells.affected_research_days.sum()) == len(weather_keys)
    result = dict(
        status="missing_input_work_queue_only_no_repair_or_dataset_admission",
        date="2026-12-08",
        input_rows=len(frame),
        complete_27_feature_rows=int((~incomplete).sum()),
        incomplete_research_keys=int(incomplete.sum()),
        missing_weather_keys=int(weather_missing.sum()),
        missing_vegetation_keys=int(vegetation_missing.sum()),
        missing_both_keys=int((weather_missing & vegetation_missing).sum()),
        weather_cell_groups=len(weather_cells),
        weather_zero_recorded_area_rows=int(
            missing_weather.weather_min_valid_area_fraction.eq(0).sum()
        ),
        weather_complete_but_not_primary_eligible_rows=int(
            (~weather_missing & ~frame.weather_primary_eligible).sum()
        ),
        vegetation_windows=window_counts,
        vegetation_total_groups=len(window_queue),
        grouping_is_planning_only_not_verified_source_reuse_or_independent_cases=True,
        replaces_v1_null_snapshot_grouping=True,
        physical_missingness_cause_verified=False,
        repairs_applied=0,
        network_requests=0,
        new_labels_training_scores_or_final_merge=False,
        original_dataset_unchanged=digest(SOURCE / "research_review.parquet")
        == receipt["artifact_sha256"]["research_review.parquet"],
        source_receipt_sha256=RECEIPT_SHA,
        source_artifact_sha256={name: digest(SOURCE / name) for name in names},
        producer_sha256=digest(Path(__file__)),
        artifacts={name: digest(out / name) for name in tables},
    )
    assert result["original_dataset_unchanged"]
    (out / "readback.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(out.relative_to(ROOT).as_posix())
    print(json.dumps(result))


if __name__ == "__main__":
    main()
