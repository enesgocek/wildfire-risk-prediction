"""Audit grouped missing-input queues using independent CSV readers and counters."""

import csv
import json
from collections import Counter
from datetime import datetime
from pathlib import Path

import pandas as pd

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
DATA = BASE / "research_assembly_review_v1/20261207T171802Z_ddc70e99/research_review.parquet"
QUEUE = BASE / "missing_input_queue_v2/20261208T161224Z_fe126378"
DATA_SHA = "b8f389c97f8cd3c7bbd7d90cd33d08e12d989ea29916f8316277909ec99db694"


def main():
    assert digest(DATA) == DATA_SHA
    receipt = json.loads((QUEUE / "readback.json").read_bytes())
    for name, expected in receipt["artifacts"].items():
        assert digest(QUEUE / name) == expected
    frame = pd.read_parquet(DATA)
    weather_fields = frame.columns[2:13].tolist()
    vegetation_fields = [c for c in frame if c.startswith("vegetation_") and "median_mean" in c]
    wmask = frame[weather_fields].isna().any(axis=1)
    vmask = frame[vegetation_fields].isna().any(axis=1)
    expected_days = {
        (r.grid_id, r.prediction_timestamp_utc): (
            int(r.missing_feature_count),
            bool(wmask[i]),
            bool(vmask[i]),
        )
        for i, r in frame.loc[wmask | vmask].iterrows()
    }
    with (QUEUE / "missing_research_days.csv").open(encoding="utf-8", newline="") as stream:
        records = list(csv.DictReader(stream))
    actual_days = {
        (r["grid_id"], r["prediction_timestamp_utc"]): (
            int(r["missing_feature_count"]),
            r["weather_missing"] == "True",
            r["vegetation_missing"] == "True",
        )
        for r in records
    }
    assert len(records) == len(actual_days) and actual_days == expected_days
    with (QUEUE / "vegetation_windows.csv").open(encoding="utf-8", newline="") as stream:
        planned = list(csv.DictReader(stream))
    counters = {}
    for length in (30, 60):
        prefix = f"vegetation_{length}d_"
        missing = (
            frame[[prefix + "ndvi_median_mean", prefix + "ndmi_median_mean"]].isna().any(axis=1)
        )
        rows = frame.loc[missing]
        assert rows[prefix + "snapshot_cutoff_utc"].isna().all()
        assert rows[prefix + "snapshot_manifest_sha256"].isna().all()
        expected = Counter(
            (r.grid_id, datetime.fromisoformat(r.prediction_timestamp_utc).strftime("%Y-%m"))
            for r in rows.itertuples()
        )
        selected = [r for r in planned if int(r["window_days"]) == length]
        actual = {
            (r["grid_id"], r["planning_month_when_snapshot_unknown"]): int(
                r["affected_research_days"]
            )
            for r in selected
        }
        assert len(actual) == len(selected) and actual == dict(expected)
        assert all(
            r["snapshot_cutoff_utc"] == r["snapshot_manifest_sha256"] == "" for r in selected
        )
        assert all(
            r["queue_group_basis"] == "cell_month_planning_bin_not_source_snapshot"
            for r in selected
        )
        counters[str(length)] = dict(
            planning_bins=len(expected), missing_day_windows=sum(expected.values())
        )
    result = dict(
        status="passed_independent_day_key_and_month_bin_audit",
        source_sha256=DATA_SHA,
        queue_receipt_sha256=digest(QUEUE / "readback.json"),
        verified_missing_day_keys=len(actual_days),
        vegetation_checks=counters,
        missing_snapshot_identities_not_invented=True,
        original_dataset_unchanged=digest(DATA) == DATA_SHA,
        new_network_labels_or_models=False,
        producer_sha256=digest(Path(__file__)),
    )
    output = QUEUE / "independent_audit.json"
    if output.exists():
        raise FileExistsError("Audit receipt is immutable")
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
