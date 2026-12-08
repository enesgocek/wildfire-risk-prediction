"""Derive common web/BI presentation tables from reviewed sources; no new scoring."""

import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import pandas as pd

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
SOURCE = BASE / "working_research_release_v1/20261207T173736Z_3223ddc8/package"
MANIFEST_SHA = "c1f277c7c9f3780d5605aef4e78ad20bb552dfaae85de5eff5b605472f50663c"


def save(path, value):
    path.write_text(
        json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )


def main():
    assert digest(SOURCE / "manifest.json") == MANIFEST_SHA
    manifest = json.loads((SOURCE / "manifest.json").read_bytes())
    names = ["working_dataset/research_review.parquet", "historical/interface/review_data.js"]
    for name in names:
        assert digest(SOURCE / name) == manifest["files"][name]["sha256"]
    payload = json.loads(
        (SOURCE / names[1]).read_text(encoding="utf-8").split("=", 1)[1].strip().rstrip(";")
    )
    frame = pd.read_parquet(SOURCE / names[0])
    assert (
        len(frame) == 44082
        and frame.target.isna().all()
        and frame.accepted_L_membership.isna().all()
    )
    assert (
        frame.daily_observation_status.eq("unknown").all()
        and not frame.negative_label_permitted.any()
    )
    features = [x["name"] for x in payload["dictionary"]]
    assert len(features) == 27 and len(payload["scenarios"]) == 9
    time = pd.to_datetime(frame.prediction_timestamp_utc, utc=True)
    assert time.eq(time.dt.normalize()).all()
    frame["date"] = time.dt.strftime("%Y-%m-%d")
    frame["cell_day_id"] = frame.grid_id + "@" + frame.date
    assert frame.cell_day_id.is_unique
    fields = [
        "cell_day_id",
        "grid_id",
        "date",
        "missing_feature_count",
        "weather_primary_eligible",
        "daily_observation_status",
        "negative_label_permitted",
    ] + features
    dataset = frame[fields].astype(object).where(pd.notna(frame[fields]), None).to_dict("records")
    dimensions = {
        r["cell_day_id"]: dict(
            cell_day_id=r["cell_day_id"],
            grid_id=r["grid_id"],
            date=r["date"],
            in_dataset=True,
            in_score_calendar=False,
        )
        for r in dataset
    }
    score_rows = []
    cohort_counts = {}
    keys = set()
    for r in payload["records"]:
        stamp = datetime.fromisoformat(r["time"])
        assert (
            stamp.hour == stamp.minute == stamp.second == 0
            and stamp.utcoffset().total_seconds() == 0
        )
        day = stamp.date().isoformat()
        key = r["grid"] + "@" + day
        cohort_counts[r["cohort"]] = cohort_counts.get(r["cohort"], 0) + 1
        dim = dimensions.setdefault(
            key,
            dict(
                cell_day_id=key,
                grid_id=r["grid"],
                date=day,
                in_dataset=False,
                in_score_calendar=False,
            ),
        )
        dim["in_score_calendar"] = True
        for i, scenario in enumerate(payload["scenarios"]):
            composite = (r["cohort"], scenario, key)
            assert composite not in keys
            keys.add(composite)
            value = r["scores"][i][0]
            assert value is None or r["eligible"]
            score_rows.append(
                dict(
                    cohort_id=r["cohort"],
                    scenario_id=scenario,
                    cell_day_id=key,
                    province=r["province"],
                    primary_eligible=r["eligible"],
                    primary_score=value,
                    score_available=value is not None,
                )
            )
    assert len(score_rows) == 80604
    tables = dict(
        FactDataset=dataset,
        DimCellDay=sorted(dimensions.values(), key=lambda r: r["cell_day_id"]),
        FactScore=score_rows,
        DimScenario=[dict(scenario_id=s) for s in payload["scenarios"]],
        DimCohort=[dict(cohort_id=s) for s in sorted(cohort_counts)],
    )
    out = (
        BASE
        / "analytics_delivery_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True)
    for name, rows in tables.items():
        save(out / (name + ".json"), rows)
    save(out / "scientific_state.json", payload["scientific_state"])
    save(out / "feature_dictionary.json", payload["dictionary"])
    contracts = [
        ROOT / "configs/analytics_delivery_contract_v1.json",
        ROOT / "configs/graduation_delivery_plan_2026_12_08.json",
    ]
    for p in contracts:
        save(out / p.name, json.loads(p.read_bytes()))
    result = dict(
        status="common_presentation_data_ready_not_native_powerbi_or_finished_web",
        date="2026-12-08",
        producer_sha256=digest(Path(__file__)),
        source_manifest_sha256=MANIFEST_SHA,
        source_sha256={n: digest(SOURCE / n) for n in names},
        contract_sha256={p.relative_to(ROOT).as_posix(): digest(p) for p in contracts},
        table_rows={k: len(v) for k, v in tables.items()},
        cohort_records=cohort_counts,
        finite_primary_scores=sum(r["score_available"] for r in score_rows),
        unscored_primary_records=sum(not r["score_available"] for r in score_rows),
        score_calendar_keys_outside_research_cohort=sum(
            not r["in_dataset"] and r["in_score_calendar"] for r in dimensions.values()
        ),
        all_source_primary_scores_copied_without_inference=True,
        new_training_or_label_or_final_merge=False,
        artifacts={
            p.name: dict(bytes=p.stat().st_size, sha256=digest(p))
            for p in out.iterdir()
            if p.is_file()
        },
    )
    save(out / "readback.json", result)
    print(out.relative_to(ROOT).as_posix())
    print(
        json.dumps(
            {
                k: v
                for k, v in result.items()
                if k not in ("artifacts", "contract_sha256", "source_sha256")
            }
        )
    )


if __name__ == "__main__":
    main()
