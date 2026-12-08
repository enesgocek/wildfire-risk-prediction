"""Verify every feature and frozen primary score after common web/BI export."""

import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import numpy as np
import pandas as pd

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
SOURCE = BASE / "working_research_release_v1/20261207T173736Z_3223ddc8/package"


def main():
    run = (ROOT / sys.argv[1]).resolve()
    assert run.is_relative_to(BASE / "analytics_delivery_v1")
    report = json.loads((run / "readback.json").read_bytes())
    for name, meta in report["artifacts"].items():
        assert digest(run / name) == meta["sha256"] and (run / name).stat().st_size == meta["bytes"]
    for name, sha in report["source_sha256"].items():
        assert digest(SOURCE / name) == sha
    for name, sha in report["contract_sha256"].items():
        assert digest(ROOT / name) == sha
    original = pd.read_parquet(SOURCE / "working_dataset/research_review.parquet")
    original["cell_day_id"] = (
        original.grid_id
        + "@"
        + pd.to_datetime(original.prediction_timestamp_utc, utc=True).dt.strftime("%Y-%m-%d")
    )
    actual = pd.DataFrame(json.loads((run / "FactDataset.json").read_bytes()))
    assert actual.cell_day_id.is_unique and len(actual) == 44082
    original = original.set_index("cell_day_id").sort_index()
    actual = actual.set_index("cell_day_id").sort_index()
    assert original.index.equals(actual.index)
    features = [r["name"] for r in json.loads((run / "feature_dictionary.json").read_bytes())]
    comparisons = 0
    for key in features:
        a, b = actual[key].to_numpy(dtype=float), original[key].to_numpy(dtype=float)
        assert np.array_equal(a, b, equal_nan=True), key
        comparisons += len(a)
    for key in (
        "missing_feature_count",
        "weather_primary_eligible",
        "daily_observation_status",
        "negative_label_permitted",
    ):
        assert actual[key].tolist() == original[key].tolist()
    payload = json.loads(
        (SOURCE / "historical/interface/review_data.js")
        .read_text()
        .split("=", 1)[1]
        .strip()
        .rstrip(";")
    )
    score = json.loads((run / "FactScore.json").read_bytes())
    keyed = {(r["cohort_id"], r["scenario_id"], r["cell_day_id"]): r for r in score}
    assert len(keyed) == len(score) == 80604
    for r in payload["records"]:
        key = r["grid"] + "@" + r["time"][:10]
        for i, scenario in enumerate(payload["scenarios"]):
            row = keyed[(r["cohort"], scenario, key)]
            assert row["primary_score"] == r["scores"][i][0]
            assert row["primary_eligible"] == r["eligible"]
            assert row["score_available"] == (r["scores"][i][0] is not None)
    dim = json.loads((run / "DimCellDay.json").read_bytes())
    lookup = {r["cell_day_id"]: r for r in dim}
    sourcekeys = {r["cell_day_id"] for r in score}
    assert len(lookup) == len(dim) == len(set(actual.index) | sourcekeys)
    for key, r in lookup.items():
        assert r["in_dataset"] == (key in actual.index)
        assert r["in_score_calendar"] == (key in sourcekeys)
    assert {r["cell_day_id"] for r in score} <= set(lookup)
    out = (
        BASE
        / "analytics_delivery_audit_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True)
    result = dict(
        status="all_features_scores_nulls_and_dimension_keys_verified",
        source_readback_sha256=digest(run / "readback.json"),
        producer_sha256=digest(Path(__file__)),
        feature_values_compared=comparisons,
        score_records_compared=len(score),
        unique_dataset_keys=len(actual),
        dimension_keys=len(dim),
        scores_outside_dataset_preserved=report["score_calendar_keys_outside_research_cohort"],
        new_prediction_or_native_powerbi_validation=False,
    )
    (out / "readback.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(out.relative_to(ROOT).as_posix())
    print(json.dumps(result))


if __name__ == "__main__":
    main()
