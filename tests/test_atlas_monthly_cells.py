"""Isolated, offline tests of the Atlas presentation boundary."""

import json
from datetime import timedelta
from unittest.mock import patch

import pytest
from shapely.geometry import box, mapping

from scripts.quality import check_atlas_monthly_cells as replay
from wildfire_risk_prediction.atlas_monthly import utc
from wildfire_risk_prediction.atlas_monthly_cells import (
    USGS_CHECKSUM_ASSETS,
    load_monthly_cells,
    monthly_view,
    official_scenes,
    province_example,
    series_for,
)
from wildfire_risk_prediction.forest_planner import LocationIndex

REF = "2026-12-01T00:00:00Z"
ISSUE = "2026-12-10T11:12:00Z"
END = "2027-01-01T00:00:00Z"


@pytest.fixture
def source():
    windows = {period: {"support": 0.91, "ndmi": 0.17, "scenes": 1} for period in ("30", "60")}
    config = {
        "reference_utc": REF,
        "model_sha256": "b" * 64,
        "satellite": {"sha256": "c" * 64},
        "cells": {"Izmir": {"grid_id": "cell-a", "name": "İzmir"}},
    }
    row = {
        "grid_id": "cell-a",
        "status": "scored",
        "issue_utc": ISSUE,
        "past_30d_ndmi": 0.17,
        "predicted_30d_ndmi": 0.13,
        "satellite_windows": windows,
        "weather": {
            "complete_hours_per_variable_per_pixel": 336,
            "area_support": 1,
            "observed_by_utc": "2026-12-10T11:11:00Z",
            "last_sample_utc": "2026-11-30T23:00:00Z",
        },
    }
    report = {
        "model_sha256": "b" * 64,
        "satellite_sha256": "c" * 64,
        "reference_utc": REF,
        "target_start_utc": "2026-12-02T00:00:00Z",
        "target_end_utc": END,
        "target_observation_used": False,
        "production_admission": False,
        "results": {"Izmir": row},
    }
    scene = {
        "grid_id": "cell-a",
        "status": "ready",
        "windows": windows,
        "observed_by_utc": "2026-12-10T09:00:00Z",
        "selected_scene_timestamps": {"good": "2026-11-29T01:00:00Z"},
    }
    satellite = {"reference_utc": REF, "results": {"Izmir": scene}}
    inputs = {
        **{str(i): i for i in range(26)},
        "known_endpoint_lead_days": 31,
        "vegetation_30d_ndmi": 0.17,
    }
    catalogue = {
        "features": [
            {"id": "not-used", "properties": {"datetime": "2026-11-23T08:00:00Z"}},
            {"id": "good", "properties": {"datetime": "2026-11-07T08:00:00Z"}},
        ]
    }
    return config, report, satellite, inputs, catalogue


@pytest.mark.parametrize(
    "change",
    [
        "late_scene",
        "other_cell",
        "used_target",
        "short_weather",
        "fewer_inputs",
        "wrong_model",
        "missing_scene",
        "moved_issue",
        "low_support",
        "wrong_reference",
        "no_area",
        "coverage_only",
        "missing_record",
        "wrong_weather_end",
    ],
)
def test_invalid_province_is_rejected(source, change):
    config, report, satellite, inputs, catalogue = source
    row = report["results"]["Izmir"]
    scenes = satellite["results"]["Izmir"]
    changes = {
        "late_scene": lambda: scenes["selected_scene_timestamps"].update(good=REF),
        "other_cell": lambda: scenes.update(grid_id="cell-b"),
        "used_target": lambda: report.update(target_observation_used=True),
        "short_weather": lambda: row["weather"].update(complete_hours_per_variable_per_pixel=335),
        "fewer_inputs": lambda: inputs.pop("0"),
        "wrong_model": lambda: report.update(model_sha256="e" * 64),
        "missing_scene": lambda: catalogue["features"].pop(),
        "moved_issue": lambda: row.update(issue_utc=REF),
        "low_support": lambda: scenes["windows"]["60"].update(support=0.79),
        "wrong_reference": lambda: config.update(reference_utc=ISSUE),
        "no_area": lambda: row["weather"].update(area_support=0.95),
        "coverage_only": lambda: satellite.update(coverage_only=True),
        "missing_record": lambda: row.update(status="missing_CDS_package"),
        "wrong_weather_end": lambda: row["weather"].update(last_sample_utc=REF),
    }
    changes[change]()
    with pytest.raises(ValueError):
        province_example("Izmir", *source)


def test_exact_cell_time_and_isolated_failure(source, tmp_path):
    config = source[0]
    example = province_example("Izmir", *source)
    assert example["last_image_utc"].startswith("2026-11-07")
    config["cells"]["Antalya"] = {"grid_id": "cell-b", "name": "Antalya"}
    (tmp_path / "configs").mkdir()
    (tmp_path / "configs/atlas_monthly_cells_v1.json").write_text(json.dumps(config))
    index = LocationIndex(
        [
            {"geometry": mapping(box(i, 0, i + 1, 1)), "properties": {"grid_id": name}}
            for i, name in enumerate(("cell-a", "cell-b"))
        ],
        {"cell-a", "cell-b"},
    )
    with patch(
        "wildfire_risk_prediction.atlas_monthly_cells.read_cell",
        side_effect=[(example, {}), ValueError("archive")],
    ):
        cells = load_monthly_cells(tmp_path, index)
    assert set(cells) == {"cell-a"}
    location = index.resolve(0.3, 0.3)
    points, context = monthly_view(location, cells, utc(ISSUE))
    assert context["experimental_ndmi"] == 0.13
    assert points == [{"name": "İzmir", "longitude": 0.5, "latitude": 0.5, "active": True}]
    for point in ((1, 0.3), (1.1, 0.3), (3, 0.3)):
        points, context = monthly_view(index.resolve(*point), cells, utc(ISSUE))
        assert context is None and not points[0]["active"]
    for now in (utc(ISSUE) - timedelta(seconds=1), utc(END)):
        assert monthly_view(location, cells, now) == ([], None)


def test_newer_reference_belongs_only_to_scored_province(tmp_path, monkeypatch):
    monkeypatch.setattr(replay, "ROOT", tmp_path)
    folder = tmp_path / "outputs/reports/dataset/atlas_ndmi_dec08_v1/test"
    folder.mkdir(parents=True)
    path = folder / "readback.json"
    report = {
        "satellite_sha256": "79f0679b4aa2861b81157d5f8ecaee82550055c60711f9b153c185bb69a5365b",
        "results": {"Antalya": {"status": "scored"}, "Mersin": {"status": "blocked_weather"}},
    }
    config = {
        "runs": {"previous": {}},
        "reference_utc": REF,
        "satellite": {"sha256": "x"},
        "cells": {key: {"run": "previous"} for key in ("Antalya", "Mersin")},
    }
    path.write_text(json.dumps(report))
    replay.prepare_candidate(config, path)
    assert series_for(config, "Mersin")["reference_utc"] == REF
    later = series_for(config, "Antalya")
    assert utc(later["reference_utc"]) == replay.NEWER
    assert later["satellite"]["sha256"] == report["satellite_sha256"]
    del config["runs"]["dec08"]["satellite"]
    with pytest.raises(KeyError):
        series_for(config, "Antalya")
    report["results"]["Izmir"] = {"status": "scored"}
    path.write_text(json.dumps(report))
    with pytest.raises(ValueError, match="unexpected_december_scope"):
        replay.prepare_candidate(config, path)


def test_duplicate_scene_cannot_replace_missing_acquisition(source):
    _, _, satellite, _, catalogue = source
    satellite["results"]["Izmir"]["selected_scene_timestamps"]["other"] = "2026-11-29T01:00:00Z"
    catalogue["features"].append(catalogue["features"][-1])
    with pytest.raises(ValueError, match="duplicate acquisition"):
        province_example("Izmir", *source)


def test_official_supplement_requires_catalogue_identity_before_reference():
    checksums = {key: "1340" + "a" * 128 for key in USGS_CHECKSUM_ASSETS}
    item = {
        "id": "official",
        "properties": {
            "datetime": "2026-11-23T08:00:00Z",
            "created": "2026-11-29T00:00:00Z",
            "updated": "2026-11-30T00:00:00Z",
        },
        "assets": {key: {"file:checksum": checksum} for key, checksum in checksums.items()},
    }
    record = {
        "missing_in_mirror": ["official"],
        "official_supplement": {"official": checksums},
        "selected_scene_timestamps": {"official": "2026-11-30T00:00:00Z"},
    }
    catalogue = {"features": [item]}
    assert official_scenes(record, catalogue, utc(REF)) == {"official": item}
    item["assets"]["red"]["file:checksum"] = "1340" + "b" * 128
    with pytest.raises(ValueError, match="invalid USGS"):
        official_scenes(record, catalogue, utc(REF))
    item["assets"]["red"]["file:checksum"] = checksums["red"]
    item["properties"]["updated"] = REF
    record["selected_scene_timestamps"]["official"] = REF
    with pytest.raises(ValueError, match="invalid USGS"):
        official_scenes(record, catalogue, utc(REF))
    record.pop("official_supplement")
    with pytest.raises(ValueError, match="unresolved"):
        official_scenes(record, catalogue, utc(REF))
