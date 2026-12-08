"""Presentation filters, nulls, read-only scope and cohort separation."""

import json
import threading
from urllib.error import HTTPError
from urllib.request import urlopen

import pytest

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.presentation_api import PresentationStore, QueryError, server


@pytest.fixture
def source(tmp_path):
    rows = [
        dict(
            cohort_id=c,
            scenario_id="s1",
            cell_day_id=k,
            province="Mersin",
            primary_eligible=v is not None,
            primary_score=v,
            score_available=v is not None,
        )
        for c, k, v in [
            ("four_province", "g1@2022-07-01", 0.0),
            ("four_province", "g2@2022-07-02", None),
            ("separate_Mersin", "g1@2022-07-01", 0.0),
            ("separate_Mersin", "g3@2022-07-02", 0.5),
        ]
    ]
    dataset = [dict(cell_day_id="g1@2022-07-01", grid_id="g1", date="2022-07-01")]
    dims = [
        dict(
            cell_day_id=f"{g}@{d}", grid_id=g, date=d, in_dataset=g == "g1", in_score_calendar=True
        )
        for g, d in [("g1", "2022-07-01"), ("g2", "2022-07-02"), ("g3", "2022-07-02")]
    ]
    tables = {
        "FactDataset": dataset,
        "DimCellDay": dims,
        "FactScore": rows,
        "DimScenario": [dict(scenario_id="s1")],
        "DimCohort": [dict(cohort_id=c) for c in ("four_province", "separate_Mersin")],
        "feature_dictionary": [],
        "scientific_state": dict(
            negative_label_permitted=False, daily_observation_status="unknown"
        ),
    }
    for name, data in tables.items():
        (tmp_path / (name + ".json")).write_text(json.dumps(data), encoding="utf-8")
    report = dict(
        table_rows={"FactDataset": 1, "FactScore": 4},
        artifacts={p.name: {"sha256": digest(p)} for p in tmp_path.iterdir()},
    )
    (tmp_path / "readback.json").write_text(json.dumps(report), encoding="utf-8")
    return tmp_path, digest(tmp_path / "readback.json")


@pytest.fixture
def store(source):
    return PresentationStore(*source)


def test_cohorts_and_null_scores_remain_separate(store):
    result = store.rows(dict(cohort="four_province", scenario="s1"))
    assert result["total"] == 2 and result["score_available"] == 1
    assert [r["primary_score"] for r in result["rows"]] == [0.0, None]
    other = store.rows(dict(cohort="separate_Mersin", scenario="s1"))
    assert other["total"] == 2 and other["score_available"] == 2


def test_date_grid_and_pagination_counts(store):
    query = dict(cohort="four_province", scenario="s1", date="2022-07-02", grid="g2", limit="1")
    result = store.rows(query)
    assert result["total"] == 1 and result["grid_counts"] == {"g2": 1}
    assert store.rows({**query, "offset": "1"})["rows"] == []


@pytest.mark.parametrize(
    "extra",
    [
        dict(limit="0"),
        dict(limit="201"),
        dict(offset="-1"),
        dict(date="2022-02-30"),
        dict(province="Unknown"),
        dict(scenario="other"),
        dict(secret="x"),
    ],
)
def test_bad_filters_fail_instead_of_silently_changing_scope(store, extra):
    with pytest.raises(QueryError):
        store.rows(
            dict(cohort="four_province", scenario="s1", **extra)
            if "scenario" not in extra
            else dict(cohort="four_province", **extra)
        )


def test_missing_dataset_row_is_not_invented(store):
    row = store.detail("g3@2022-07-02")
    assert row["features"] is None and row["identity"]["in_dataset"] is False
    assert row["scientific_state"]["negative_label_permitted"] is False


def test_modified_data_is_rejected(source):
    folder, expected = source
    (folder / "FactScore.json").write_text("[]")
    with pytest.raises(ValueError, match="artifact changed"):
        PresentationStore(folder, expected)


def test_http_returns_only_declared_routes(store):
    http = server(store, port=0)
    worker = threading.Thread(target=http.serve_forever, daemon=True)
    worker.start()
    root = f"http://127.0.0.1:{http.server_port}"
    try:
        with urlopen(root + "/api/scores?cohort=four_province&scenario=s1") as response:
            assert json.load(response)["total"] == 2
        for suffix, code in [
            ("/../.env", 404),
            ("/api/train", 404),
            ("/api/scores?cohort=four_province&cohort=separate_Mersin&scenario=s1", 400),
            ("/api/scores", 400),
        ]:
            with pytest.raises(HTTPError) as exc:
                urlopen(root + suffix)
            assert exc.value.code == code
    finally:
        http.shutdown()
        http.server_close()
        worker.join()
