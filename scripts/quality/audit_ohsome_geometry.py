"""Audit the received road geometry using no contributor names or personal keys."""

import json
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import pandas as pd
import pyarrow.parquet as pq
import shapely
from shapely.geometry import box

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.road_measurements import measure_linework

ROOT = Path(__file__).resolve().parents[2]
FINISH = ROOT / "outputs/reports/dataset/ohsome_geometry_finish_v1/20261208T195042Z_ed0a98da"
SOURCE = ROOT / "outputs/reports/dataset/ohsome_controls_download_v1/20261208T184350Z_d3782b99"
PLAN = ROOT / "outputs/reports/dataset/ohsome_controls_plan_v1/20261208T181243Z_9d1b634b/plan.json"


def main():
    receipt = json.loads((FINISH / "readback.json").read_text(encoding="utf-8"))
    assert receipt["status"] == "one_geometry_received_not_feature_acceptance"
    assert receipt["attempts"] == 1 and receipt["original_checkpoint_unchanged"] is True
    contract = receipt["plan"]
    assert digest(PLAN) == contract["source_plan_sha256"]
    assert digest(SOURCE / "state.json") == contract["source_state_sha256"]
    assert digest(ROOT / "scripts/quality/finish_ohsome_geometry.py") == contract["producer_sha256"]
    state = json.loads((SOURCE / "state.json").read_text(encoding="utf-8"))
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    queries = {q["id"]: q for q in plan["queries"]}
    assert contract["query"] == queries["unit_sample_geometry"]
    assert contract["query"]["body"] == queries["unit_sample_stats"]["body"]
    for record in state["completed"]:
        assert digest(SOURCE / record["artifact"]) == record["sha256"]
    artifact = FINISH / "unit_sample_geometry.parquet"
    assert digest(artifact) == receipt["artifact_sha256"]
    assert artifact.stat().st_size == receipt["bytes_received"] <= 1_500_000
    # Deliberately do not load user_name, user_id or changeset_id.
    columns = [
        "osm_type",
        "osm_id",
        "edit_timestamp",
        "valid_to_timestamp",
        "tags",
        "geom",
        "clipped",
    ]
    table = pq.read_table(artifact, columns=columns)
    geometries = shapely.from_wkb(table.column("geom").to_pylist())
    aoi = box(*contract["query"]["body"]["aoi"])
    measured = measure_linework(geometries, aoi)
    ids = list(
        zip(table.column("osm_type").to_pylist(), table.column("osm_id").to_pylist(), strict=True)
    )
    assert len(ids) == len(set(ids))
    cutoff = pd.Timestamp(contract["query"]["body"]["time"])
    edited = pd.to_datetime(table.column("edit_timestamp").to_pandas(), utc=True)
    valid_to = pd.to_datetime(table.column("valid_to_timestamp").to_pandas(), utc=True)
    assert edited.notna().all() and valid_to.notna().all()
    assert (edited <= cutoff).all() and (valid_to > cutoff).all()
    stats = json.loads((SOURCE / "unit_sample_stats.json").read_text(encoding="utf-8"))
    assert stats["result"]["timestamp"] == [contract["query"]["body"]["time"]]
    api_value = stats["result"]["value"][0]
    rounding_matches = api_value == round(measured["wgs84_geodesic_m"])
    assert rounding_matches and measured["wgs84_geodesic_m"] > 0
    types = Counter()
    for tags in table.column("tags").to_pylist():
        tags = tags if isinstance(tags, dict) else dict(tags)
        types[str(tags.get("highway", "missing"))] += 1
    output = (
        ROOT
        / "outputs/reports/dataset/ohsome_geometry_audit_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    result = {
        "version": "ohsome_geometry_audit_v1",
        "created_at_utc": datetime.now(UTC).isoformat(),
        "auditor_sha256": digest(Path(__file__)),
        "measurement_helper_sha256": digest(
            ROOT / "src/wildfire_risk_prediction/road_measurements.py"
        ),
        "finish_receipt_sha256": digest(FINISH / "readback.json"),
        "geometry_sha256": digest(artifact),
        "source_state_sha256": digest(SOURCE / "state.json"),
        "source_stats_sha256": digest(SOURCE / "unit_sample_stats.json"),
        "plan_sha256": digest(PLAN),
        "snapshot": cutoff.isoformat(),
        "measurements": measured,
        "api_raw_length": api_value,
        "absolute_difference_m": abs(api_value - measured["wgs84_geodesic_m"]),
        "nearest_integer_metre_matches_in_this_sample": rounding_matches,
        "all_features_within_requested_area": True,
        "all_edit_and_valid_to_intervals_cover_snapshot": True,
        "duplicate_OSM_object_rows": 0,
        "highway_tag_record_counts": dict(types),
        "clipped_record_count": int(sum(table.column("clipped").to_pylist())),
        "privacy": "contributor_fields_not_loaded; private_API_key_not_used_or_stored",
        "same_as_ground_truth_physical_network_or_ignition": False,
        "full_four_province_road_feature_table_admitted": False,
        "new_labels_models_or_final_merge": False,
        "2025_final_scientific_values_opened": False,
    }
    (output / "readback.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "output": str(output.relative_to(ROOT)),
                "records": len(table),
                "geodesic_m": measured["wgs84_geodesic_m"],
                "API_raw": api_value,
                "difference_m": result["absolute_difference_m"],
                "sample_checks_passed": True,
            }
        )
    )


if __name__ == "__main__":
    main()
