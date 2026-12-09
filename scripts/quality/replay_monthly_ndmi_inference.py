"""Limited 2022 input-only replay from admitted components; never refit a model."""

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from shapely.geometry import shape
from xgboost import XGBRegressor

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.monthly_ndmi_inference import (
    FEATURES,
    LANDSCAPE,
    METHODS,
    VEGETATION,
    WEATHER,
    feature_units,
    predict_prepared,
    prepare_features,
)

ROOT = Path(__file__).resolve().parents[2]


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def matching_cutoff(path, cutoff):
    parquet = pq.ParquetFile(path)
    index = parquet.schema.names.index("issue_cutoff_utc")
    groups = []
    for number in range(parquet.num_row_groups):
        stats = parquet.metadata.row_group(number).column(index).statistics
        if stats is None or stats.min <= cutoff <= stats.max:
            groups.append(number)
    frame = parquet.read_row_groups(groups).to_pandas()
    return frame[frame.issue_cutoff_utc.eq(cutoff)].set_index("grid_id", verify_integrity=True)


def make_payload(grid, cutoff, weather, vegetation, landscape, issued):
    stamp = pd.Timestamp(cutoff)
    sources = {}
    for group, fields, row in (
        ("weather", WEATHER, weather),
        ("vegetation", VEGETATION, vegetation),
        ("landscape", LANDSCAPE, landscape),
    ):
        sources[group] = {
            "method": METHODS[group],
            "spatial_support": "native_pixels_AOI_area_weighted",
            "values": {name: float(row[name]) for name in fields},
            "units": {name: feature_units(name) for name in fields},
            "historical_publication_time_known": False,
        }
    sources["weather"].update(
        full_valid_area=bool(weather.weather_primary_eligible),
        window_start_utc=weather.weather_source_window_start_utc,
        window_end_exclusive_utc=weather.weather_source_window_end_exclusive_utc,
        last_sample_utc=weather.source_last_timestamp_utc,
        rain_interval_end_utc=weather.rain_interval_end_utc,
    )
    for hours in (24, 72, 168, 336):
        sources["weather"][f"rain_{hours}h_start_exclusive_utc"] = weather[
            f"rain_{hours}h_interval_start_exclusive_utc"
        ]
    sources["vegetation"]["windows"] = {
        str(days): {
            "support_to_aoi_ratio": float(vegetation[f"vegetation_{days}d_support_to_aoi_ratio"]),
            "start_utc": (stamp - timedelta(days=days)).isoformat(),
            "end_exclusive_utc": cutoff,
            "latest_batch_acquisition_utc": vegetation[
                f"vegetation_{days}d_batch_latest_acquisition_utc"
            ],
        }
        for days in (30, 60)
    }
    sources["landscape"]["reference_year"] = int(landscape.reference_year)
    return {
        "grid_id": grid,
        "reference_cutoff_utc": cutoff,
        "issued_at_utc": issued,
        "target_endpoint_utc": (
            stamp + timedelta(days=int(vegetation.known_endpoint_lead_days))
        ).isoformat(),
        "mode": "retrospective_replay",
        "sources": sources,
    }


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true")
    if not parser.parse_args().run:
        print("No data opened. Use --run for the limited eight-key replay.")
        return
    release = read_json(ROOT / "configs/monthly_ndmi_release_v1.json")
    selection_path = ROOT / "configs/monthly_ndmi_assistant_selection_v1.json"
    selection = read_json(selection_path)
    assert selection["features"] == FEATURES
    base = ROOT / release["dataset_path"]
    hashes = {}

    def verify(path, expected):
        actual = digest(path)
        assert actual == expected, "input hash changed: " + str(path.relative_to(ROOT))
        hashes[path.relative_to(ROOT).as_posix()] = actual

    verify(base / "manifest.json", release["dataset_manifest_sha256"])
    manifest = read_json(base / "manifest.json")
    review_path = ROOT / manifest["review_path"]
    verify(review_path, manifest["review_file_sha256"])
    review = read_json(review_path)
    for group in ("weather", "vegetation", "landscape"):
        part = review["parts"][group]
        verify(ROOT / part["manifest_path"], part["manifest_sha256"])
        for path, expected in part["files"].items():
            verify(ROOT / path, expected)
    verify(base / "tuning.parquet", manifest["artifacts"]["tuning.parquet"]["sha256"])
    verify(ROOT / selection["model"], selection["model_sha256"])
    verify(ROOT / selection["candidate_result"], selection["candidate_result_sha256"])
    result = read_json(ROOT / selection["candidate_result"])
    predictions = (ROOT / selection["candidate_result"]).parent / "predictions.parquet"
    verify(predictions, result["artifacts_sha256"]["predictions.parquet"])
    # Project only inputs and keys. Targets and future observation-quality columns stay unread.
    accepted = pq.read_table(
        base / "tuning.parquet", columns=["grid_id", "issue_cutoff_utc"] + FEATURES
    ).to_pandas()
    previous = (
        pq.read_table(predictions, columns=["grid_id", "issue_cutoff_utc", "predicted_ndmi"])
        .to_pandas()
        .set_index(["grid_id", "issue_cutoff_utc"], verify_integrity=True)
    )
    static = (
        pq.read_table(ROOT / review["component_paths"]["landscape"])
        .to_pandas()
        .set_index("grid_id", verify_integrity=True)
    )
    allowed = set(static.index)
    grid_geo = ROOT / "data/interim/grid_aoi_parts.geojson"
    hashes[grid_geo.relative_to(ROOT).as_posix()] = digest(grid_geo)
    geometries = {
        item["properties"]["grid_id"]: shape(item["geometry"]).centroid
        for item in read_json(grid_geo)["features"]
        if item["properties"]["grid_id"] in allowed
    }
    model = XGBRegressor(n_jobs=4)
    model.load_model(ROOT / selection["model"])
    assert model.get_booster().feature_names == FEATURES
    issued = datetime.now(UTC).isoformat()
    cases, missing = [], []
    for cutoff in ("2022-06-01T00:00:00+00:00", "2022-09-01T00:00:00+00:00"):
        weather = matching_cutoff(ROOT / review["component_paths"]["weather"], cutoff)
        vegetation = matching_cutoff(ROOT / review["component_paths"]["vegetation"], cutoff)
        eligible = accepted[accepted.issue_cutoff_utc.eq(cutoff)].set_index(
            "grid_id", verify_integrity=True
        )
        for province, lon, lat in (
            ("Antalya", 30.6, 37.05),
            ("Mugla", 28.3, 37.1),
            ("Izmir", 27.1, 38.35),
            ("Mersin", 34.5, 36.9),
        ):
            grid = min(
                geometries,
                key=lambda key: (geometries[key].x - lon) ** 2 + (geometries[key].y - lat) ** 2,
            )
            if grid not in eligible.index:
                missing.append(
                    {
                        "province_reference": province,
                        "grid_id": grid,
                        "cutoff": cutoff,
                        "reason": "not_in_accepted_main_2022_rows",
                    }
                )
                continue
            payload = make_payload(
                grid, cutoff, weather.loc[grid], vegetation.loc[grid], static.loc[grid], issued
            )
            prepared = prepare_features(payload, allowed)
            assert prepared["ready"], prepared["errors"]
            actual = prepared["frame"].to_numpy()[0]
            expected = eligible.loc[grid, FEATURES].to_numpy(dtype=float)
            assert np.array_equal(actual, expected), (
                "prepared features differ from accepted training method"
            )
            prediction = predict_prepared(
                payload, allowed, model, selection["output_mode"], selection["tree_count"]
            )
            old_value = float(previous.loc[(grid, cutoff), "predicted_ndmi"])
            error = abs(prediction["predicted_future_30d_ndmi"] - old_value)
            assert error <= 1e-8, "decoded model prediction changed"
            cases.append(
                dict(
                    province_reference=province,
                    payload=payload,
                    result=prediction,
                    feature_max_abs_difference=float(np.max(np.abs(actual - expected))),
                    previous_prediction_abs_difference=error,
                )
            )
    assert cases, "no admitted replay keys"
    output = (
        ROOT
        / "outputs/reports/dataset/monthly_ndmi_inference_replay_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    summary = dict(
        status="passed_limited_retrospective_input_replay",
        created_at_utc=issued,
        cases=cases,
        excluded_requested_cases=missing,
        rows=len(cases),
        feature_comparisons=len(cases) * len(FEATURES),
        source_hashes=hashes,
        selection_sha256=digest(selection_path),
        producer_sha256=digest(Path(__file__)),
        inference_code_sha256=digest(
            ROOT / "src/wildfire_risk_prediction/monthly_ndmi_inference.py"
        ),
        new_training=False,
        targets_or_future_quality_columns_read=False,
        final_2025_values_opened=False,
        production_admission=False,
        current_inputs_validated=False,
    )
    (output / "readback.json").write_text(
        json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    print("PASS", len(cases), "keys;", len(cases) * len(FEATURES), "features; max difference 0")
    print(output.relative_to(ROOT))


if __name__ == "__main__":
    main()
