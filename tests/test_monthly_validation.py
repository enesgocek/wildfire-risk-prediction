"""Synthetic tests of regional, timing and local data checks. No production downloads."""

import json
from datetime import UTC, datetime
from hashlib import sha512

import numpy as np
import pandas as pd
import pytest

from scripts.quality import check_atlas_monthly_cells as replay
from scripts.quality import verify_atlas_ndmi_december_provinces as dec
from scripts.quality.describe_ndmi_detections import daily, summary
from scripts.training import validate_monthly_regions as regions
from scripts.training.validate_monthly_regions import holdout, interval


def test_border_excluded_from_fit_even_when_primary_province_differs():
    overlap = pd.DataFrame(
        {"province": ["A", "A", "B", "B"], "grid_id": ["a", "both", "both", "b"]}
    )
    train = pd.DataFrame({"grid_id": ["a", "both", "both", "b"]})
    test = overlap.iloc[[0, 2, 3]]
    fit, check = holdout(train, test, overlap, "A")
    assert list(fit.grid_id) == ["b"]
    assert list(check.grid_id) == ["a"]
    with pytest.raises(ValueError, match="province_leak"):
        holdout(train, test, overlap.iloc[1:], "A")


def test_paired_block_preserves_constant_improvement():
    data = np.arange(1, 12)[:, None] * np.array([[3, 4]])
    assert interval(data, 5, 250) == [25, 25, 25]
    with pytest.raises(ValueError, match="bad_block"):
        interval(data, len(data))


def test_export_keeps_four_cells_and_rejects_changed_predictions(tmp_path, monkeypatch):
    monkeypatch.setattr(regions, "ROOT", tmp_path)
    frame = pd.DataFrame(
        dict(
            grid_id=["a", "b", "c", "d"],
            issue_cutoff_utc="2023-01-01T00:00:00Z",
            province=["Antalya", "İzmir", "Mersin", "Muğla"],
            single_province=True,
            actual_future_ndmi=0.4,
            persistence_ndmi=0.1,
            candidate_ndmi=0.3,
            held_out_ndmi=0.2,
        )
    )
    pred = tmp_path / "predictions.parquet"
    frame.to_parquet(pred, index=False)
    report = {"prediction_sha256": dec.digest(pred)}
    for key, column in [("original", "candidate_ndmi"), ("held_out", "held_out_ndmi")]:
        report[key] = {"scores": {"all": regions.metrics(frame, column)}}
    (tmp_path / "results.json").write_text(json.dumps(report))
    regions.export_comparison(tmp_path)
    csv = next((tmp_path / "outputs/presentation").glob("*.csv"))
    result = pd.read_csv(csv, sep=";", decimal=",", encoding="utf-8-sig")
    assert result.shape == (4, 11)
    assert list(result["İl"]) == list(frame.province)
    np.testing.assert_allclose(result["Asıl model mutlak hata"], 0.1)
    pred.write_bytes(b"incomplete")
    with pytest.raises(ValueError, match="changed_predictions"):
        regions.export_comparison(tmp_path)


def test_no_carry_over_into_next_month_or_missing_cutoff():
    start = pd.to_datetime(["2020-02-29", "2020-03-01", "2020-03-15"], utc=True)
    frame = pd.DataFrame(
        dict(
            start=start,
            month=start.month,
            year=start.year,
            grid_id="a",
            wooded=True,
            lower_ndmi=[True, False, True],
        )
    )
    days = daily(frame)
    assert len(days) == 15 and days.day.nunique() == 15
    assert not days.day.dt.day.eq(8).any()
    days["detected"] = days.day.dt.day == 1
    counts = summary(days, ["lower_ndmi"]).set_index("lower_ndmi")
    assert counts.loc[False, "signal_days"] == 1
    assert counts.loc[True, "signal_days"] == 0
    assert "negative_label" not in counts


def test_only_complete_unchanged_usgs_files(tmp_path):
    product = "LC08_L2SP_176034_20261127_20261208_02_T1"
    assets = {}
    item = {"id": product + "_SR", "assets": assets}
    for key, suffix in {k: s[0] for k, s in dec.BANDS.items()}.items():
        (tmp_path / f"{product}_{suffix}").write_bytes(b"original")
        assets[key] = {"file:checksum": "1340" + sha512(b"original").hexdigest()}
    with pytest.raises(ValueError, match="missing_USGS_file"):
        dec.local_usgs_files(item, tmp_path)
    mtl = tmp_path / f"{product}_MTL.txt"
    mtl.write_bytes(b"metadata")
    assets["MTL.txt"] = {"file:checksum": "1340" + sha512(b"metadata").hexdigest()}
    paths, hashes = dec.local_usgs_files(item, tmp_path)
    assert paths["MTL.txt"] == mtl and hashes.keys() == assets.keys()
    mtl.write_bytes(b"changed")
    with pytest.raises(ValueError, match="checksum_mismatch"):
        dec.local_usgs_files(item, tmp_path)


def test_replay_stages_only_newer_ready_cell(tmp_path, monkeypatch):
    monkeypatch.setattr(replay, "ROOT", tmp_path)
    monkeypatch.setattr(dec, "BASE", tmp_path / "base")
    monkeypatch.setattr(dec, "scope_for", lambda ref: {"A": "a", "B": "b"})
    monkeypatch.setattr(replay, "scope_for", dec.scope_for)

    class Clock(datetime):
        @classmethod
        def now(cls, tz=UTC):
            return datetime(2026, 12, 20, tzinfo=tz)

    monkeypatch.setattr(replay, "datetime", Clock)
    ref = dec.NEWER.replace(day=15)
    folder = dec.output_base(ref) / "receipt"
    folder.mkdir(parents=True)
    satellite, report = folder / "satellite.json", folder / "readback.json"
    cfg = {
        "reference_utc": dec.NEWER.isoformat(),
        "model_sha256": "hash",
        "runs": {"old": {}},
        "cells": {"A": {"grid_id": "a", "run": "old"}, "B": {"grid_id": "b", "run": "old"}},
    }
    satellite.write_text(
        json.dumps(
            {
                "reference_utc": ref.isoformat(),
                "coverage_only": False,
                "results": {
                    "A": {"grid_id": "a", "status": "ready"},
                    "B": {"grid_id": "b", "status": "blocked"},
                },
            }
        )
    )
    row = {
        "reference_utc": ref.isoformat(),
        "target_end_utc": dec.scheduled_endpoint(ref).isoformat(),
        "model_sha256": "hash",
        "production_admission": False,
        "target_observation_used": False,
        "satellite_sha256": dec.digest(satellite),
        "results": {
            "A": {"grid_id": "a", "status": "scored", "issue_utc": "2026-12-19T12:00:00Z"},
            "B": {"grid_id": "b", "status": "blocked"},
        },
    }
    report.write_text(json.dumps(row))
    replay.stage_refresh(cfg, report, satellite)
    assert replay.series_for(cfg, "A")["reference_utc"] == ref.isoformat()
    assert cfg["cells"]["B"]["run"] == "old"
    with pytest.raises(ValueError, match="no_valid_advance"):
        replay.stage_refresh(cfg, report, satellite)
    satellite.write_text("{}")
    with pytest.raises(ValueError):
        replay.stage_refresh(cfg, report, satellite)


@pytest.mark.parametrize("day", [15, 22, 29])
def test_december_schedule(day):
    ref = dec.NEWER.replace(day=day)
    assert dec.scheduled_endpoint(ref) == datetime(2027, 1, day, tzinfo=UTC)
    assert dec.output_base(ref).name == f"atlas_ndmi_dec{day}_v1"
