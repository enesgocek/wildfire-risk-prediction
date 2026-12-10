"""Catalog completeness and strict time/credential retention guards."""

import importlib.util
import json
from datetime import UTC, datetime
from pathlib import Path

import pytest
from shapely.geometry import box, mapping

from scripts.quality.audit_atlas_ndmi_availability import conservative_timestamp
from scripts.quality.audit_atlas_ndmi_panel import SUMMER, catalogue
from wildfire_risk_prediction.landsat_local_pilot import PilotStop

spec = importlib.util.spec_from_file_location(
    "spatial_runner",
    Path(__file__).resolve().parents[1] / "scripts/quality/run_landsat_spatial_compatibility.py",
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def response(stamp="2022-06-01T00:00:00Z"):
    return {
        "features": [
            {
                "id": "example",
                "collection": "landsat-c2-l2",
                "geometry": mapping(box(25, 35, 26, 36)),
                "properties": {
                    "datetime": stamp,
                    "platform": "landsat-8",
                    "landsat:collection_category": "T1",
                },
                "assets": {
                    key: {"href": "https://test.blob.core.windows.net/a/b?sig=private"}
                    for key in module.ASSETS
                },
            }
        ],
        "links": [],
    }


def test_unfinished_catalog_is_not_truncated_into_valid_feature():
    data = response()
    data["links"] = [{"rel": "next", "href": "next"}]
    with pytest.raises(PilotStop, match="incomplete_catalog"):
        module.safe_scenes(data, box(25, 35, 26, 36), datetime(2022, 7, 1, tzinfo=UTC))


def test_catalog_at_cutoff_is_not_past_data():
    with pytest.raises(PilotStop, match="empty_or_duplicate"):
        module.safe_scenes(
            response("2022-07-01T00:00:00Z"), box(25, 35, 26, 36), datetime(2022, 7, 1, tzinfo=UTC)
        )


def test_signed_query_is_never_in_retained_scientific_catalog():
    rows = module.safe_scenes(response(), box(25, 35, 26, 36), datetime(2022, 7, 1, tzinfo=UTC))
    assert len(rows) == 1 and "private" not in str(rows) and "?" not in str(rows)


@pytest.mark.parametrize("matched", [1, 2])
def test_usgs_next_cursor_requires_proof_that_all_rows_were_returned(tmp_path, matched):
    archive = tmp_path / "archive"
    archive.mkdir()
    data = response()
    data["features"][0]["id"] = "LC08_L2SP_176034_20220601_20220604_02_T1_SR"
    data.update(numberMatched=matched, numberReturned=1, links=[{"rel": "next"}])
    (archive / "usgs_catalog.json").write_text(json.dumps(data), encoding="utf-8")
    arguments = ("usgs", box(25, 35, 26, 36), (SUMMER,), tmp_path, [archive])
    if matched == 2:
        with pytest.raises(PilotStop, match="catalog_incomplete_page"):
            catalogue(*arguments, local_only=True)
    else:
        rows, evidence = catalogue(*arguments, local_only=True)
        assert list(rows) == ["LC08_L2SP_176034_20220601"]
        assert evidence["retained"]


def test_catalogue_time_cannot_override_later_band_revision_or_missing_receipt():
    scene = {
        "datetime": "2022-06-01T13:00:00Z",
        "catalog_created": "2022-06-08T08:00:00Z",
        "catalog_updated": None,
        "assets": {band: band for band in module.ASSETS},
    }
    early = {
        "status": 200,
        "storage_created_utc": "2022-06-07T08:00:00Z",
        "storage_last_modified_utc": "2022-06-07T08:00:00Z",
    }
    receipts = {band: early.copy() for band in module.ASSETS}
    assert conservative_timestamp(scene, receipts) == datetime(2022, 6, 8, 8, tzinfo=UTC)
    receipts["qa_pixel"]["storage_last_modified_utc"] = "2022-07-02T08:00:00Z"
    assert conservative_timestamp(scene, receipts) > SUMMER
    receipts["qa_radsat"] = {"stop": "http_403"}
    assert conservative_timestamp(scene, receipts) is None
