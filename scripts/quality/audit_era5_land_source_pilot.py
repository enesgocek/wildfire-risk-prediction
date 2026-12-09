"""Read both bounded CDS downloads and prepare point weather, without inference."""

import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import pandas as pd
import pyarrow.parquet as pq

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.era5_land_arco_point import read_point_zip, summarize_point

ROOT = Path(__file__).resolve().parents[2]
GRID = "E6933_5K_V1_C546_R883"
RAW = ROOT / "data/raw/external/era5_land_current_pilot_v1"
FILES = [
    (
        "historical",
        "4f01ce0ae7138e696d80fb819c466b5a.zip",
        "d482174b1010923cb81ad479c8070833e35ccdebaddfff1caafd62d45859a14b",
        "2022-06-01T00:00:00Z",
    ),
    (
        "recent",
        "1e3cb17d0e451d1e1415c9ef9554c88f.zip",
        "acb3a204ebaa85f6018922a9468673b01dc289e18231c79dcf925277c349803a",
        "2026-11-29T00:00:00Z",
    ),
]


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true")
    if not parser.parse_args().run:
        print("No data opened. Use --run for the two downloaded point samples.")
        return
    plan_path = ROOT / "configs/era5_land_source_pilot_v1.json"
    plan = load(plan_path)
    assert plan["maximum_manual_requests"] == 2 and plan["grid_id"] == GRID
    assert (
        sum((RAW / item[1]).stat().st_size for item in FILES)
        <= plan["maximum_accepted_total_download_bytes"]
    )
    weights_root = ROOT / "data/interim/meteorology"
    weight_manifest = weights_root / "era5_land_weights_manifest.json"
    manifest = load(weight_manifest)
    grids_path = weights_root / "era5_land_grid_areas.csv"
    weights_path = weights_root / "era5_land_area_weights.csv"
    assert digest(grids_path) == manifest["grid_areas_sha256"]
    assert digest(weights_path) == manifest["weights_sha256"]
    areas = pd.read_csv(grids_path)
    assert areas.grid_id.eq(GRID).sum() == 1
    index = areas.index[areas.grid_id.eq(GRID)][0]
    weights = pd.read_csv(weights_path)
    overlaps = weights[weights.grid_index.eq(index)]
    assert len(overlaps) == 1 and int(overlaps.iloc[0].pixel_index) == 2254
    ratio = float(overlaps.iloc[0].area_m2 / areas.iloc[index].area_m2)
    assert abs(ratio - 1) <= 1e-9
    a, _, c, _, e, f = manifest["transform"]
    pixel_row, pixel_col = divmod(2254, manifest["width"])
    lon, lat = c + a * (pixel_col + 0.5), f + e * (pixel_row + 0.5)
    assert abs(lon - 28.3) < 1e-8 and abs(lat - 37.1) < 1e-8
    output = (
        ROOT
        / "outputs/reports/dataset/era5_land_source_audit_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    samples = {}
    for role, name, expected_hash, cutoff in FILES:
        path = RAW / name
        assert digest(path) == expected_hash, "download bytes changed"
        hourly, members = read_point_zip(path, cutoff=cutoff, latitude=lat, longitude=lon)
        summary = summarize_point(hourly, cutoff=cutoff)
        hourly.reset_index(names="timestamp_utc").to_parquet(
            output / f"{role}_hourly.parquet", index=False
        )
        samples[role] = dict(
            raw=path.relative_to(ROOT).as_posix(),
            raw_sha256=expected_hash,
            raw_bytes=path.stat().st_size,
            members=members,
            reference_cutoff_utc=cutoff,
            variable_count=6,
            hours_per_variable=336,
            summary=summary,
        )
    source = (
        ROOT
        / "outputs/reports/dataset/monthly_ndmi_environment_v1/20261209T002123Z_bc6d1294"
        / "past_weather.parquet"
    )
    previous = (
        ROOT
        / "outputs/reports/dataset/era5_land_source_pilot_v1/20261209T155027Z_e50f7d14"
        / "readback.json"
    )
    assert digest(source) == load(previous)["existing_component_sha256"]
    parquet = pq.ParquetFile(source)
    cutoff = "2022-06-01T00:00:00+00:00"
    field = parquet.schema.names.index("issue_cutoff_utc")
    groups = [
        i
        for i in range(parquet.num_row_groups)
        if parquet.metadata.row_group(i).column(field).statistics.min
        <= cutoff
        <= parquet.metadata.row_group(i).column(field).statistics.max
    ]
    frame = parquet.read_row_groups(groups).to_pandas()
    frame = frame[frame.grid_id.eq(GRID) & frame.issue_cutoff_utc.eq(cutoff)]
    assert len(frame) == 1
    old = frame.iloc[0]
    comparisons = [
        {
            "feature": name,
            "official_ARCO": value,
            "existing_component": float(old[name]),
            "abs_difference": abs(value - float(old[name])),
        }
        for name, value in samples["historical"]["summary"]["values"].items()
    ]
    pd.DataFrame(comparisons).to_csv(output / "historical_comparison.csv", index=False)
    result = dict(
        status="passed_strict_two_point_sample_readback_not_general_source_admission",
        created_at_utc=datetime.now(UTC).isoformat(),
        grid_id=GRID,
        native_pixel_index=2254,
        latitude=lat,
        longitude=lon,
        AOI_native_overlap_ratio=ratio,
        samples=samples,
        historical_comparison=comparisons,
        input_hashes={
            p.relative_to(ROOT).as_posix(): digest(p)
            for p in [plan_path, weight_manifest, grids_path, weights_path, source, previous]
        },
        code_hashes={
            p.relative_to(ROOT).as_posix(): digest(p)
            for p in [Path(__file__), ROOT / "src/wildfire_risk_prediction/era5_land_arco_point.py"]
        },
        current_model_executed=False,
        new_training=False,
        current_satellite_features_ready=False,
        production_admission=False,
        final_2025_values_opened=False,
    )
    result["artifacts"] = {p.name: digest(p) for p in output.iterdir() if p.is_file()}
    (output / "readback.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    print("PASS two samples; 4032 raw values; 22 point summaries; no model execution")
    print(output.relative_to(ROOT))
    print("Recent summaries:", samples["recent"]["summary"]["values"])


if __name__ == "__main__":
    main()
