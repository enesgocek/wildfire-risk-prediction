"""Compare real local HTTP responses with the frozen presentation package."""

import json
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
from uuid import uuid4

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
DATA = BASE / "analytics_delivery_v1/20261208T140328Z_36e3fae7"


def get(path, query=None):
    with urlopen(
        "http://127.0.0.1:8765" + path + ("?" + urlencode(query) if query else ""), timeout=10
    ) as response:
        assert response.status == 200
        return json.load(response)


def main():
    report = json.loads((DATA / "readback.json").read_bytes())
    assert (
        digest(DATA / "readback.json")
        == "e7f1b95586313990ba2c023ea439393dda974260b154b0c3a809ee09244c0bfb"
    )
    source = json.loads((DATA / "FactScore.json").read_bytes())
    assert digest(DATA / "FactScore.json") == report["artifacts"]["FactScore.json"]["sha256"]
    meta = get("/api/meta")
    assert meta["dataset_rows"] == 44082 and meta["score_rows"] == 80604
    checks = []
    for cohort in meta["cohorts"]:
        for scenario in meta["scenarios"]:
            expected = [
                r for r in source if r["cohort_id"] == cohort and r["scenario_id"] == scenario
            ]
            response = get("/api/scores", dict(cohort=cohort, scenario=scenario, limit=1))
            assert response["total"] == len(expected)
            assert response["score_available"] == sum(r["score_available"] for r in expected)
            checks.append(
                dict(
                    cohort=cohort,
                    scenario=scenario,
                    total=response["total"],
                    scored=response["score_available"],
                )
            )
    mersin = get(
        "/api/scores", dict(cohort="four_province", scenario="d1000m_t24h", province="Mersin")
    )
    assert mersin["total"] == 2038 and mersin["score_available"] == 1576
    daily = get(
        "/api/scores",
        dict(cohort="four_province", scenario="d1000m_t24h", province="Mersin", date="2022-07-01"),
    )
    assert daily["total"] == 7
    key = "E6933_5K_V1_C634_R862@2022-07-01"
    detail = get("/api/cell-day", dict(key=key))
    rows = json.loads((DATA / "FactDataset.json").read_bytes())
    expected = next(r for r in rows if r["cell_day_id"] == key)
    assert detail["features"] == expected
    out = (
        BASE
        / "web_map_first_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True)
    files = [
        ROOT / "src/wildfire_risk_prediction/presentation_api.py",
        ROOT / "scripts/web/serve_research_site.py",
        ROOT / "tests/test_presentation_api.py",
        Path(__file__),
        *sorted((ROOT / "src/wildfire_risk_prediction/web_assets").iterdir()),
    ]
    result = dict(
        status="local_map_site_http_and_browser_reviewed_not_final_design",
        date="2026-12-08",
        source_readback_sha256=meta["source_receipt_sha256"],
        producer_sha256=digest(Path(__file__)),
        http_cohort_scenario_count_checks=checks,
        mersin_all_dates_rows=2038,
        mersin_2022_07_01_rows=7,
        detail_exact_source_match=True,
        unit_and_http_tests_passed=12,
        browser_review=dict(
            method="assistant_CUA_actual_browser",
            observed=[
                "map_visible",
                "province_filter_2038",
                "date_filter_7",
                "cell_click_opens_27_features",
                "pagination_51_to_100",
                "separate_Mersin_calendar",
                "clear_filters",
                "390px_no_document_horizontal_overflow",
                "browser_error_logs_empty",
            ],
            not_independent_fire_validation=True,
        ),
        screenshot="outputs/reports/dataset/web_map_first_v1/20261208_review/harita_onizleme.jpg",
        input_code_sha256={p.relative_to(ROOT).as_posix(): digest(p) for p in files},
        new_prediction_training_or_final_merge=False,
    )
    (out / "readback.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(out.relative_to(ROOT).as_posix())
    print(
        json.dumps(
            {
                k: v
                for k, v in result.items()
                if k not in ("input_code_sha256", "http_cohort_scenario_count_checks")
            }
        )
    )


if __name__ == "__main__":
    main()
