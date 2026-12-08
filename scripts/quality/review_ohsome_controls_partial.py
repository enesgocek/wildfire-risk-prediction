"""Audit received road statistics and keep the missing geometry check explicit."""

import csv
import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from shapely.geometry import box, shape

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / "outputs/reports/dataset/ohsome_controls_download_v1/20261208T184350Z_d3782b99"
PLAN = ROOT / "outputs/reports/dataset/ohsome_controls_plan_v1/20261208T181243Z_9d1b634b/plan.json"
PLAN_SHA = "c3719504f51f7f16c863f2697dabd4a56a6890a72c3dd36e5fe61a82532aa7f1"


def main():
    assert digest(PLAN) == PLAN_SHA
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    state = json.loads((RUN / "state.json").read_text(encoding="utf-8"))
    assert state["plan_sha256"] == PLAN_SHA
    assert state["status"] == "stopped_network_or_response_check"
    queries = {q["id"]: q for q in plan["queries"]}
    observed = {}
    for record in state["completed"]:
        key = record["id"]
        assert key not in observed
        query = queries[key]
        artifact = RUN / record["artifact"]
        assert artifact.name == key + ".json" and query["kind"] == "json"
        assert digest(artifact) == record["sha256"]
        assert artifact.stat().st_size == record["bytes"] <= query["response_bytes_max"]
        parsed = json.loads(artifact.read_text(encoding="utf-8"))
        assert parsed["apiVersion"] == "2.1.3"
        assert parsed["result"]["timestamp"] == [query["body"]["time"]]
        values = parsed["result"]["value"]
        assert len(values) == 1 and type(values[0]) in (int, float) and values[0] >= 0
        assert query["body"]["clip"] is True
        assert query["body"]["filter"] == "highway=* and geometry:line"
        assert record["response_checks"]["received_raw_length"] == values[0]
        observed[key] = values[0]
    assert len(observed) == 12
    assert set(queries) - set(observed) == {"unit_sample_geometry"}
    assert state["attempted_new_requests"] == 13
    diagnostics = list(RUN.glob("safe_error_diagnostic_*.json"))
    assert len(diagnostics) == 1
    diagnostic = json.loads(diagnostics[0].read_text(encoding="utf-8"))
    assert diagnostic["state_sha256"] == digest(RUN / "state.json")
    assert diagnostic["http_error_metadata"] == []
    assert diagnostic["state_status"] == state["status"]
    for name, sha in plan["inputs_sha256"].items():
        assert digest(ROOT / name) == sha
    original = json.loads(
        (ROOT / plan["cached_original_forest_response"]).read_text(encoding="utf-8")
    )
    assert original["result"]["value"] == [0]
    poly = shape(queries["urban_polygon_equivalence"]["body"]["aoi"])
    bbox = box(*queries["urban_bbox_equivalence"]["body"]["aoi"])
    assert poly.equals(bbox)
    assert observed["urban_polygon_equivalence"] == observed["urban_bbox_equivalence"]
    rows = []
    for control in plan["urban_controls"]:
        for date, suffix in [("2017-12-31", "20171231"), ("2022-01-01", "20220101")]:
            rows.append(
                {
                    "province": control["province"],
                    "grid_id": control["grid_id"],
                    "snapshot_date": date,
                    "aoi_area_km2": control["aoi_area_km2"],
                    "received_length_raw": observed[control["id"] + "_" + suffix],
                    "unit_independently_verified": False,
                    "feature_admitted_to_training": False,
                }
            )
    output = (
        ROOT
        / "outputs/reports/dataset/ohsome_controls_review_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    table = output / "urban_control_raw_values.csv"
    with table.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    last_time = datetime.fromisoformat(state["completed"][-1]["received_at_utc"])
    elapsed = (datetime.fromisoformat(state["updated_at_utc"]) - last_time).total_seconds()
    result = {
        "version": "ohsome_controls_review_v1",
        "created_at_utc": datetime.now(UTC).isoformat(),
        "reviewer_sha256": digest(Path(__file__)),
        "plan_sha256": PLAN_SHA,
        "source_state_sha256": digest(RUN / "state.json"),
        "source_driver_diagnostic_sha256": digest(diagnostics[0]),
        "received_artifacts_sha256": {r["artifact"]: r["sha256"] for r in state["completed"]},
        "table_sha256": digest(table),
        "completed_statistics": 12,
        "missing_geometry": 1,
        "received_bytes": sum(r["bytes"] for r in state["completed"]),
        "all_four_urban_controls_positive_at_both_dates": all(
            r["received_length_raw"] > 0 for r in rows
        ),
        "original_forest_raw_values": {
            "2017-12-31": 0,
            "2022-01-01": observed["original_forest_20220101"],
        },
        "equivalent_polygon_bbox_raw_value": observed["urban_polygon_equivalence"],
        "small_unit_sample_raw_value": observed["unit_sample_stats"],
        "seconds_after_last_stat_before_stop": elapsed,
        "stop_is_compatible_with_30s_socket_timeout_not_proven": 30 <= elapsed <= 35,
        "empty_HTTP_error_list_is_transfer_success": False,
        "unit_and_coverage_or_physical_road_absence_admitted": False,
        "map_changes_are_proven_new_physical_roads": False,
        "labels_models_2025_final_values_or_final_merge": False,
    }
    (output / "readback.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "output": str(output.relative_to(ROOT)),
                "received_statistics": 12,
                "missing_geometry": 1,
                "received_bytes": result["received_bytes"],
                "last_elapsed_seconds": elapsed,
            }
        )
    )


if __name__ == "__main__":
    main()
