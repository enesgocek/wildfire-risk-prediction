"""Record checked spatial candidates; do not bind daily features or create labels."""

import copy
import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import pandas as pd

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.public_road_archive import write_json

ROOT = Path(__file__).resolve().parents[2]
PERIODS = [
    {
        "year": 2018,
        "download": "public_road_archive_download_v1/20261208T224515Z_81bfe1d7",
        "archive_audit": "public_road_archive_audit_v1/20261208T225505Z_1aab853e",
        "context": "public_road_context_v1/20261208T225915Z_ec188a50",
        "context_audit": "public_road_context_audit_v1/20261208T230129Z_70b98619",
        "file": "turkey-180101.osm.pbf",
        "expected_sha256": "edc0ba3d3a0e15e2fa2b070a5193b13bceb336631fb3b7d74994c670a28b3929",
    },
    {
        "year": 2022,
        "download": "public_road_archive_2022_download_v1/20261208T230852Z_d5a8f589",
        "archive_audit": "public_road_archive_2022_audit_v1/20261208T231304Z_95f1a4d2",
        "context": "public_road_context_2022_v1/20261208T231219Z_e43a5da7",
        "context_audit": "public_road_context_2022_audit_v1/20261208T232855Z_db7b786d",
        "file": "turkey-220101.osm.pbf",
        "expected_sha256": "75bfb785073c301c116dd54061294c7871041df1b742e2696fb398130b81880b",
    },
]
LEGACY = {
    (
        "outputs/reports/dataset/research_assembly_review_v1/"
        "20261207T171802Z_ddc70e99/research_review.parquet"
    ): "b8f389c97f8cd3c7bbd7d90cd33d08e12d989ea29916f8316277909ec99db694",
    "configs/forest_conditions_product_direction_v1.json": (
        "2db29b7bb3a46c8d160889596d1f687dcacddef991f630cb4d1bdf29026a1f90"
    ),
}


def main():
    for name, sha in LEGACY.items():
        if digest(ROOT / name) != sha:
            raise ValueError("Legacy research data or product direction changed")
    summaries, pins, key_sets = [], {}, []
    for period in PERIODS:
        base = ROOT / "outputs/reports/dataset"
        download = base / period["download"]
        context = base / period["context"]
        paths = {
            "download": download / "state.json",
            "context": context / "readback.json",
            "archive_audit": base / period["archive_audit"] / "readback.json",
            "context_audit": base / period["context_audit"] / "readback.json",
        }
        records = {key: json.loads(path.read_text(encoding="utf-8")) for key, path in paths.items()}
        for path in paths.values():
            pins[str(path.relative_to(ROOT))] = digest(path)
        source = download / period["file"]
        if digest(source) != period["expected_sha256"]:
            raise ValueError("Archived source bytes changed")
        if records["archive_audit"]["archive_sha256"] != period["expected_sha256"]:
            raise ValueError("Source compression audit belongs to other bytes")
        if not records["archive_audit"]["all_compression_streams_checked"]:
            raise ValueError("Source compression audit incomplete")
        if (
            records["archive_audit"]["source_state_sha256"]
            != pins[str(paths["download"].relative_to(ROOT))]
        ):
            raise ValueError("Source state changed after compression audit")
        if (
            records["context_audit"]["candidate_receipt_sha256"]
            != pins[str(paths["context"].relative_to(ROOT))]
        ):
            raise ValueError("Context receipt changed after independent audit")
        if (
            records["context_audit"]["all_cell_area_and_ratio_checks"] != 2889
            or records["context_audit"]["independent_length_cells"] != 25
        ):
            raise ValueError("Independent context coverage incomplete")
        for name, sha in records["context"]["artifact_pins"].items():
            if digest(context / name) != sha:
                raise ValueError("Spatial candidate artifact changed")
        features = pd.read_parquet(context / "cell_road_context.parquet")
        if len(features) != 2889 or features.grid_id.duplicated().any():
            raise ValueError("Unexpected spatial key scope")
        key_sets.append(set(features.grid_id))
        summaries.append(
            {
                "reference_year": period["year"],
                "source_reference_time_utc": records["context"]["snapshot_utc"],
                "source_available_time_utc": None,
                "context_path": str((context / "cell_road_context.parquet").relative_to(ROOT)),
                "context_sha256": records["context"]["artifact_pins"]["cell_road_context.parquet"],
                "source_archive_sha256": period["expected_sha256"],
                "archive_bytes": source.stat().st_size,
                "checked_compression_blocks": records["archive_audit"]["blocks"],
                "mapped_way_records_in_aoi": records["context"]["aoi_mapped_way_count"],
                "cell_rows": len(features),
                "cells_with_mapped_lines": records["context"]["cells_with_mapped_lines"],
                "zero_mapped_line_cells": records["context"]["zero_mapped_line_cells"],
                "independent_length_comparisons": 25,
                "physical_network_completeness_known": False,
            }
        )
    if key_sets[0] != key_sets[1]:
        raise ValueError("Dated contexts have different study-cell sets")
    old_registry = ROOT / "configs/multifactor_feature_registry_v1.json"
    registry = copy.deepcopy(json.loads(old_registry.read_text(encoding="utf-8")))
    registry.update(
        version="multifactor_feature_registry_v2",
        update_date="2026-12-09",
        previous_registry_sha256=digest(old_registry),
    )
    group = next(item for item in registry["groups"] if item["id"] == "historical_roads")
    group.update(
        priority="two_dated_spatial_candidates_checked_daily_assignment_pending",
        prepared_columns=["mapped_highway_length_km", "mapped_highway_density_km_per_km2"],
        quality_column="intersecting_mapped_way_count",
        unprepared_candidates=["distance_to_mapped_road"],
        source_periods=summaries,
        sources=["https://download.geofabrik.de/europe/turkey/index.html"],
        historical_blockers=group["blockers"],
        blockers=[
            "daily_year_assignment_and_operational_availability_not_accepted",
            "physical_network_completeness_unknown",
            "not_identical_to_old_ohsome_snapshot_dates",
        ],
        temporal_rules={
            "future_map_assignment_forbidden": True,
            "source_reference_time_is_not_publication_time": True,
            "daily_feature_join_performed": False,
        },
    )
    new_registry = ROOT / "configs/multifactor_feature_registry_v2.json"
    if new_registry.exists():
        if json.loads(new_registry.read_text(encoding="utf-8")) != registry:
            raise ValueError("Existing versioned registry differs")
    else:
        write_json(new_registry, registry)
    output = (
        ROOT
        / "outputs/reports/dataset/public_road_source_recovery_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    result = {
        "version": "public_road_source_recovery_v1",
        "created_at_utc": datetime.now(UTC).isoformat(),
        "local_record_date": "2026-12-09",
        "producer_sha256": digest(Path(__file__)),
        "periods": summaries,
        "receipt_pins": pins,
        "legacy_pins_unchanged": LEGACY,
        "registry_v2_sha256": digest(new_registry),
        "unique_study_cells": 2889,
        "cell_snapshot_rows": 5778,
        "independent_length_comparisons": 50,
        "previous_API_body_bytes": 43_944_029,
        "public_archive_file_bytes": sum(row["archive_bytes"] for row in summaries),
        "second_acquisition_combined_cap_bytes": 768 * 1024**2,
        "temporal_assignment_status": "proposal_only_no_daily_binding",
        "operational_asof_availability_accepted": False,
        "old_ohsome_queries_completed": False,
        "new_labels_models_scoring_or_final_merge": False,
        "2025_final_scientific_values_opened": False,
    }
    write_json(output / "readback.json", result)
    print("Sonuc klasoru:", output.relative_to(ROOT))
    print(
        "PASS two_spatial_contexts_5778_rows_50_checks; gunluk baglama veya nihai kabul degildir."
    )


if __name__ == "__main__":
    main()
