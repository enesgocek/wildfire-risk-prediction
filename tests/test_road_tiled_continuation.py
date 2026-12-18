"""Exact spatial partitions, immutable successful cache and combined budgets."""

import importlib.util
from pathlib import Path

import pytest
from shapely.geometry import box
from shapely.ops import unary_union

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "tiled_driver", ROOT / "scripts/quality/continue_road_tiles.py"
)
driver = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(driver)


@pytest.mark.parametrize("bounds", [[27, 36, 29, 38], [26.25, 37.83, 28.51, 39.41]])
def test_exact_box_union_without_area_overlap(bounds):
    tiles = [box(*b) for b in driver.split_box(bounds)]
    assert unary_union(tiles).equals(box(*bounds))
    assert sum(g.area for g in tiles) == pytest.approx(box(*bounds).area)


def test_reuses_successful_antalyan_source_and_only_partitions_the_remaining_seven():
    if not (ROOT / driver.SOURCE_RUN / "state.json").is_file():
        pytest.skip("Local research archive required: road_tiled_continuation")
    contract, runtime, _ = driver.prepare_contract()
    assert len(runtime["queries"]) == 28
    assert len(contract["partition_proof"]) == 7
    assert all(q["original_query_id"] != "Antalya_20171231" for q in runtime["queries"])
    assert {q["body"]["time"] for q in runtime["queries"]} == {
        "2017-12-31T00:00:00Z",
        "2022-01-01T00:00:00Z",
    }
    assert len({q["id"] for q in runtime["queries"]}) == 28
    cached = contract["reused_sources"][0]
    assert digest(ROOT / cached["path"]) == cached["sha256"]


def test_all_previous_consumption_included_in_hard_budget():
    if not (ROOT / driver.SOURCE_RUN / "state.json").is_file():
        pytest.skip("Local research archive required: road_tiled_continuation")
    contract, runtime, sha = driver.prepare_contract()
    assert contract["previous_consumed_bytes"] == 36_826_766
    assert runtime["body_budget_bytes"] + contract["previous_consumed_bytes"] == 512 * 1024**2
    assert contract["max_combined_attempts"] == 31
    assert all(q["max_body_bytes"] == 16 * 1024**2 for q in runtime["queries"])
    assert len(sha) == 64
