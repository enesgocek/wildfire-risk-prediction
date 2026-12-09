"""Offline audit of retained geometry and consumer responses; no inference or live requests."""

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import pyarrow.parquet as pq

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.fire_weather_service import parse_indices
from wildfire_risk_prediction.forest_planner import DayEvidence, ForestPlanner, LocationIndex

ROOT = Path(__file__).resolve().parents[2]
CALENDAR = ROOT / (
    "outputs/reports/dataset/fire_weather_calendar_probe_v1/20261209T142505Z_e1d7cbe5"
)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true")
    if not parser.parse_args().run:
        print("No data access. --run checks geometry and cached responses, no model or HTTP.")
        return
    release_path = ROOT / "configs/monthly_ndmi_release_v1.json"
    release = load(release_path)
    manifest_path = ROOT / release["dataset_path"] / "manifest.json"
    assert digest(manifest_path) == release["dataset_manifest_sha256"]
    manifest = load(manifest_path)
    review_path = ROOT / manifest["review_path"]
    assert digest(review_path) == manifest["review_file_sha256"]
    review = load(review_path)
    static = ROOT / review["component_paths"]["landscape"]
    assert (
        digest(static) == review["parts"]["landscape"]["files"][static.relative_to(ROOT).as_posix()]
    )
    retained = pq.read_table(static, columns=["grid_id"]).column("grid_id").to_pylist()
    assert len(retained) == len(set(retained)) == 2889
    current_receipt_path = ROOT / "configs/monthly_ndmi_current_source_receipt_v1.json"
    receipt = load(current_receipt_path)
    for artifact in receipt["artifacts"].values():
        assert digest(ROOT / artifact["path"]) == artifact["sha256"]
    satellite = load(ROOT / receipt["artifacts"]["satellite_report"]["path"])
    geometry_path = ROOT / "data/interim/grid_aoi_parts.geojson"
    assert (
        digest(geometry_path)
        == satellite["input_hashes"][geometry_path.relative_to(ROOT).as_posix()]
    )
    features = load(geometry_path)["features"]
    locations = LocationIndex(features, retained)
    for grid, geometry in zip(locations.ids, locations.geometries, strict=True):
        point = geometry.representative_point()
        resolved = locations.resolve(point.x, point.y)
        assert resolved["unique_monthly_cell"] == grid
    calendar_path = CALENDAR / "readback.json"
    assert (
        digest(calendar_path) == "c95807e88a2394e99fa59e12fcbe151e30c36c4a3f0a8458e6d2ac73b214df58"
    )
    evidence = []
    raw_hashes = {}
    for row in load(calendar_path)["records"]:
        raw = CALENDAR / row["response_file"]
        assert digest(raw) == row["response_sha256"]
        raw_hashes[raw.relative_to(ROOT).as_posix()] = row["response_sha256"]
        if row["indices"] is not None:
            indices = parse_indices(raw.read_text(encoding="utf-8"))
            assert indices == row["indices"]
            value = indices["fwi"]
        else:
            try:
                parse_indices(raw.read_text(encoding="utf-8"))
            except ValueError:
                value = None
            else:
                raise AssertionError("blank negative control became numeric")
        evidence.append(
            DayEvidence(
                longitude=row["longitude"],
                latitude=row["latitude"],
                provider_day=row["valid_day"],
                fwi=value,
                retrieved_at_utc=row["retrieved_at_utc"],
                response_sha256=row["response_sha256"],
            )
        )
    monthly = load(ROOT / receipt["artifacts"]["diagnostic_report"]["path"])
    planner = ForestPlanner(locations, evidence, monthly)
    now = datetime.now(UTC).isoformat()
    cases = [
        ("Mugla_week", 28.3, 37.1, "2026-12-10", 7),
        ("Antalya_day", 30.6, 37.05, "2026-12-10", 1),
        ("Izmir_day", 27.1, 38.35, "2026-12-10", 1),
        ("Mersin_day", 34.5, 36.9, "2026-12-10", 1),
        ("unavailable_far_day", 28.3, 37.1, "2027-01-15", 1),
        ("nearby_point_not_same_source_point", 28.301, 37.1, "2026-12-10", 1),
        ("unsupported_city", 28.98, 41.01, "2026-12-10", 1),
    ]
    results = {
        name: planner.plan(lon, lat, day, count, now_utc=now)
        for name, lon, lat, day, count in cases
    }
    assert results["Mugla_week"]["coverage"] == "supported"
    assert locations.resolve(28.3, 37.1)["unique_monthly_cell"] == monthly["grid_id"]
    assert results["unsupported_city"]["coverage"] == "outside_supported_area"
    for result in results.values():
        assert result["period_summary"]["peak_class"] is None
        assert all(r["tone"] == "neutral_gray" for r in result["days"])
        assert result["monthly_context"]["state"] == "not_admitted"
        for forbidden in (
            "source_fwi",
            "temperature_mean_c",
            "experimental_predicted",
            "model.ubj",
        ):
            assert forbidden not in json.dumps(result)
    assert results["nearby_point_not_same_source_point"]["days"][0]["state"] == "unavailable"
    output = (
        ROOT
        / "outputs/reports/dataset/forest_planner_audit_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    for name, result in results.items():
        (output / (name + ".json")).write_text(
            json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    paths = [
        release_path,
        manifest_path,
        review_path,
        static,
        geometry_path,
        calendar_path,
        current_receipt_path,
        ROOT / "configs/forest_planner_product_v1.json",
        ROOT / "src/wildfire_risk_prediction/forest_planner.py",
        ROOT / "src/wildfire_risk_prediction/fire_danger_presentation.py",
        ROOT / "src/wildfire_risk_prediction/fire_weather_service.py",
    ]
    report = dict(
        status="offline_consumer_location_day_logic_passed_source_admission_still_open",
        created_at_utc=now,
        retained_cells=len(retained),
        source_geometry_features=len(features),
        representative_points_checked=len(retained),
        response_cases=len(results),
        source_records=len(evidence),
        all_actual_days_gray=True,
        current_inference_or_training=False,
        training_tables_opened=False,
        final_2025_values_opened=False,
        live_HTTP_requests=0,
        web_started=False,
        general_monthly_admission=False,
        production_admission=False,
        input_hashes={p.relative_to(ROOT).as_posix(): digest(p) for p in paths},
        raw_response_hashes=raw_hashes,
        output_hashes={p.name: digest(p) for p in output.iterdir()},
        producer_sha256=digest(Path(__file__)),
    )
    (output / "readback.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(output.relative_to(ROOT))
    print("2889 representative locations; 7 consumer scenarios; no source or product admission.")


if __name__ == "__main__":
    main()
