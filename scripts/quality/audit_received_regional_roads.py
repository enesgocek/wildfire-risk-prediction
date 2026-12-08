"""Audit only completed immutable sources while the bounded batch may still run."""

import argparse
import hashlib
import json
import math
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import pandas as pd
import pyarrow.parquet as pq
import shapely
from continue_road_regional_diagnostic import PLAN, parent, prepare_contract
from pyproj import Geod
from shapely.geometry import box

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
COLUMNS = [
    "osm_type",
    "osm_id",
    "version",
    "minor_version",
    "edit_timestamp",
    "valid_to_timestamp",
    "geom",
    "tags",
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", required=True)
    args = parser.parse_args()
    run = parent.inside_root(args.run)
    if not run.is_relative_to(ROOT / "outputs/reports/dataset/road_regional_diagnostic_v2"):
        raise ValueError("Unexpected source directory")
    contract, runtime, contract_sha = prepare_contract()
    saved_contract = json.loads((run / "contract.json").read_text(encoding="utf-8"))
    if saved_contract != contract:
        raise ValueError("Source contract changed")
    # Read a single atomic snapshot; do not hash a later state during an active batch.
    state_bytes = (run / "state.json").read_bytes()
    state = json.loads(state_bytes)
    completed = parent.validate_cached(state, runtime, run, contract_sha)
    if not completed:
        raise ValueError("No completed sources to audit")
    queries = {q["id"]: q for q in runtime["queries"]}
    summaries = []
    geod = Geod(ellps="WGS84")
    for record in state["attempts"]:
        if record["status"] != parent.SUCCESS:
            continue
        query = queries[record["query_id"]]
        path = run / record["artifact"]
        # No user_name, user_id, changeset_id or road-name values are loaded/reported.
        table = pq.read_table(path, columns=COLUMNS)
        geometries = shapely.from_wkb(table.column("geom").to_pylist())
        if (
            shapely.is_missing(geometries).any()
            or shapely.is_empty(geometries).any()
            or not shapely.is_valid(geometries).all()
        ):
            raise ValueError("Missing, empty or invalid road geometry")
        types = set(shapely.get_type_id(geometries).tolist())
        if not types.issubset({1, 5}):
            raise ValueError("Non-line geometry in mapped-road extract")
        aoi = box(*query["body"]["aoi"])
        if not shapely.covers(aoi.buffer(1e-9), geometries).all():
            raise ValueError("Road line outside requested box")
        identity = pd.DataFrame(
            {
                name: table.column(name).to_pylist()
                for name in ["osm_type", "osm_id", "version", "minor_version"]
            }
        )
        if identity.isna().any().any() or identity.duplicated(["osm_type", "osm_id"]).any():
            raise ValueError("Missing or duplicate object identity within snapshot")
        cutoff = pd.Timestamp(query["body"]["time"])
        edited = pd.to_datetime(table.column("edit_timestamp").to_pandas(), utc=True)
        valid_to = pd.to_datetime(table.column("valid_to_timestamp").to_pandas(), utc=True)
        if (
            not edited.notna().all()
            or not valid_to.notna().all()
            or not (edited <= cutoff).all()
            or not (valid_to > cutoff).all()
        ):
            raise ValueError("Source edit/valid-to interval does not cover snapshot")
        for tags in table.column("tags").to_pylist():
            if not tags or "highway" not in dict(tags):
                raise ValueError("Mapped-road source missing highway tag")
        length_m = sum(geod.geometry_length(g) for g in geometries)
        if not math.isfinite(length_m) or length_m < 0:
            raise ValueError("Invalid geodesic length")
        summaries.append(
            {
                "query_id": query["id"],
                "snapshot": query["body"]["time"],
                "artifact_sha256": record["sha256"],
                "bytes": path.stat().st_size,
                "line_records": len(table),
                "geodesic_length_m_in_query_box": length_m,
                "duplicate_OSM_objects_within_file": 0,
                "all_intervals_cover_snapshot": True,
                "all_geometries_within_query_box": True,
            }
        )
    output = (
        ROOT
        / "outputs/reports/dataset/regional_road_audit_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    result = {
        "created_at_utc": datetime.now(UTC).isoformat(),
        "producer_sha256": digest(Path(__file__)),
        "source_run": str(run.relative_to(ROOT)),
        "contract_sha256": contract_sha,
        "state_snapshot_sha256": hashlib.sha256(state_bytes).hexdigest(),
        "state_status_at_snapshot": state["status"],
        "source_plan": PLAN,
        "completed_sources_audited": len(summaries),
        "sources": summaries,
        "union_of_overlapping_province_boxes_done": False,
        "per_cell_road_feature_table_admitted": False,
        "contributor_personal_fields_loaded": False,
        "labels_training_or_final_merge": False,
        "limits": "Box totals overlap; not province totals or physical-network ground truth",
    }
    (output / "readback.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("Inceleme klasoru:", output.relative_to(ROOT))
    print("PASS completed_source_geometry_time_identity; dosya:", len(summaries))


if __name__ == "__main__":
    main()
