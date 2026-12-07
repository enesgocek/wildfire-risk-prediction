"""Reproduce only previously scored 2022 records from the assembled research table."""

import json
import time
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import numpy as np
import pandas as pd
import xgboost as xgb

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
ASSEMBLY = BASE / "research_assembly_review_v1/20261207T171802Z_ddc70e99"
MODELS = BASE / "primary_weather_rank_run_v1/20261123T143258Z_35678270"
PACKAGE = BASE / "working_research_release_v1/20261207T173736Z_3223ddc8/package"
KEYS = ["grid_id", "prediction_timestamp_utc"]
SCORE = "new_primary_weather_source_score_not_probability"


def aligned_inputs(data, saved, fields):
    """No positional joins, future dates, duplicate keys, or newly scoreable missing rows."""
    if data.duplicated(KEYS).any() or saved.duplicated(KEYS).any():
        raise ValueError("Duplicate replay key")
    if not saved.prediction_timestamp_utc.str.startswith("2022-").all():
        raise ValueError("Replay is limited to previously scored 2022 keys")
    joined = saved[KEYS].merge(data, on=KEYS, how="left", validate="one_to_one", indicator=True)
    if not joined._merge.eq("both").all():
        raise ValueError("Missing assembly key")
    for field in ("target", "accepted_L_membership"):
        if not joined[field].isna().all() or not saved[field].isna().all():
            raise ValueError("Unexpected target assignment")
    if not (
        joined.daily_observation_status.eq("unknown").all()
        and saved.daily_observation_status.eq("unknown").all()
        and joined.negative_label_permitted.eq(False).all()
    ):
        raise ValueError("Changed observation or negative-label policy")
    eligible = (
        np.isfinite(joined[fields].to_numpy(dtype=float)).all(axis=1)
        & joined.weather_primary_eligible.eq(True).to_numpy()
    )
    if not np.array_equal(eligible, saved.primary_weather_and_dynamic_15_eligible):
        raise ValueError("Changed score support")
    return joined, eligible


def main():
    start = time.monotonic()
    pins = {
        ASSEMBLY
        / "readback.json": "0e4cb3c9c767faf05599fd0ec20f9ea1eb06cc4809f9bcf409694704f0bf723b",
        ASSEMBLY / "research_review.parquet": (
            "b8f389c97f8cd3c7bbd7d90cd33d08e12d989ea29916f8316277909ec99db694"
        ),
        MODELS
        / "readback.json": "004f7d27d6b0f1825b2b00d7a2825b311e2483b5f2d73c7063cadd9b45b2946d",
        PACKAGE
        / "manifest.json": "c1f277c7c9f3780d5605aef4e78ad20bb552dfaae85de5eff5b605472f50663c",
    }
    if any(digest(p) != h for p, h in pins.items()):
        raise ValueError("Pinned replay input changed")
    model_record = json.loads((MODELS / "readback.json").read_bytes())
    fields = model_record["features"]
    if len(fields) != 15 or xgb.__version__ != "3.4.1":
        raise ValueError("Frozen feature/runtime contract")
    scenarios = sorted(
        {
            Path(p).parent.as_posix()
            for p in model_record["artifact_sha256"]
            if p.endswith("/ranker.json")
        }
    )
    if len(scenarios) != 9:
        raise ValueError("Nine frozen models required")
    manifest = json.loads((PACKAGE / "manifest.json").read_bytes())
    ui_path = PACKAGE / "historical/interface/review_data.js"
    # Verify the immutable UI source through the package manifest before parsing JSON.
    file_records = manifest["files"]
    expected = file_records["historical/interface/review_data.js"]["sha256"]
    if digest(ui_path) != expected:
        raise ValueError("Frozen interface data changed")
    pins[ui_path] = expected
    raw = ui_path.read_text(encoding="utf-8").strip()
    prefix = "globalThis.RESEARCH_DATA="
    if not raw.startswith(prefix) or not raw.endswith(";"):
        raise ValueError("Unexpected UI data format")
    ui = json.loads(raw[len(prefix) : -1])
    if ui["scenarios"] != scenarios:
        raise ValueError("Changed UI scenario order")
    displayed = [r for r in ui["records"] if r["cohort"] == "four_province"]
    display_keys = [(r["grid"], r["time"]) for r in displayed]
    if len(set(display_keys)) != len(display_keys):
        raise ValueError("Repeated UI key")
    data = pd.read_parquet(ASSEMBLY / "research_review.parquet")
    if len(data) != 44082:
        raise ValueError("Frozen assembly scope")
    summaries = []
    for index, scenario in enumerate(scenarios):
        if time.monotonic() - start > 300:
            raise ValueError("Replay time limit")
        model_path = MODELS / scenario / "ranker.json"
        score_path = MODELS / scenario / "four_province_scores.csv"
        for path in (model_path, score_path):
            expected = model_record["artifact_sha256"][path.relative_to(MODELS).as_posix()]
            if digest(path) != expected:
                raise ValueError("Frozen model or score changed")
            pins[path] = expected
        saved = pd.read_csv(score_path, float_precision="round_trip")
        joined, eligible = aligned_inputs(data, saved, fields)
        if list(saved[KEYS].itertuples(index=False, name=None)) != display_keys:
            raise ValueError("UI keys differ from archived scored keys")
        model = xgb.XGBRanker(n_jobs=2)
        model.load_model(model_path)
        model.set_params(n_jobs=2)
        if model.get_booster().feature_names != fields:
            raise ValueError("Frozen model feature order")
        replay = np.full(len(joined), np.nan)
        replay[eligible] = model.predict(joined.loc[eligible, fields]).astype(float)
        np.testing.assert_array_equal(replay, saved[SCORE].to_numpy())
        ui_values = np.array(
            [np.nan if r["scores"][index][0] is None else r["scores"][index][0] for r in displayed]
        )
        np.testing.assert_array_equal(replay, ui_values)
        np.testing.assert_array_equal(eligible, [r["eligible"] for r in displayed])
        summaries.append(
            {
                "scenario": scenario,
                "existing_2022_rows": len(joined),
                "exact_finite_scores": int(eligible.sum()),
                "preserved_unscored_rows": int((~eligible).sum()),
                "maximum_absolute_difference": 0.0,
                "archived_scores_and_UI_data_exact": True,
            }
        )
    if any(digest(p) != h for p, h in pins.items()):
        raise ValueError("Replay input closure failed")
    out = (
        BASE
        / "assembled_model_replay_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True, exist_ok=False)
    report = {
        "status": "assembled_features_reproduce_archived_2022_scores_and_UI_data_exactly",
        "analysis_date": "2026-12-08",
        "cohort": "four_province",
        "year": 2022,
        "features": fields,
        "scenarios": summaries,
        "new_models_fitted": 0,
        "new_dates_or_keys_scored": 0,
        "new_per_row_scores_exported": False,
        "risk_validation_or_target_acceptance": False,
        "final_merge": False,
        "UI_data_verified_but_browser_render_not_performed": True,
        "input_sha256": {p.relative_to(ROOT).as_posix(): h for p, h in pins.items()},
        "producer_sha256": digest(Path(__file__)),
        "elapsed_seconds": time.monotonic() - start,
    }
    (out / "readback.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(out.relative_to(ROOT).as_posix())
    print(
        json.dumps(
            {
                "status": report["status"],
                "scenarios": len(summaries),
                "score_comparisons": sum(r["exact_finite_scores"] for r in summaries),
                "elapsed_seconds": report["elapsed_seconds"],
            }
        )
    )


if __name__ == "__main__":
    main()
