"""Fresh complete 2018-2023 cached-source readback and a label-free future calendar."""

import bisect
import calendar
import hashlib
import io
import json
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

import geopandas as gpd
import numpy as np
import pandas as pd

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.public_road_archive import write_json
from wildfire_risk_prediction.vegetation_source_integrity import check_raw_shard, check_table

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "data/interim/vegetation/full_grid_v1"
BASELINE = (
    ROOT
    / "outputs/reports/dataset/future_vegetation_inventory_v1"
    / "20261208T173053Z_712d008a/readback.json"
)
PARTS = ROOT / "data/interim/grid_aoi_parts.geojson"
SCOPE = (
    ROOT / "outputs/reports/dataset/water_scope_v1/20261014T185242Z_f2e469bd/grid_water_scope.csv"
)


def main():
    begun = time.monotonic()
    if digest(BASELINE) != "f367aaaeec66ed22776369fb30b28c2c7ae4c205ee56136199907773444c71ff":
        raise ValueError("Prior inventory receipt changed")
    if digest(SCOPE) != "5ab988c0b59a51a92763187359bb84588929f95926d827d6e5d177a8aa329946":
        raise ValueError("Retained-cell scope changed")
    baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
    paths = sorted(
        p / "manifest.json"
        for p in SOURCE.iterdir()
        if p.is_dir() and p.name[:4] in {str(y) for y in range(2018, 2024)}
    )
    if len(paths) != 355:
        raise ValueError("Expected 355 allowed-period snapshots")
    parts = gpd.read_file(PARTS)
    parts_sha = digest(PARTS)
    if parts_sha != "f589f6027d28ce1911d080763e195062dcaaf4e9567fb4072d14c454bf28a2f9":
        raise ValueError("AOI geometry source changed")
    code_pins = {
        "helper_sha256": digest(ROOT / "src/wildfire_risk_prediction/vegetation.py"),
        "runner_sha256": digest(ROOT / "scripts/landcover/prepare_vegetation_full_grid.py"),
    }
    areas = dict(zip(parts.grid_id, parts.aoi_area_km2 * 1e6, strict=True))
    scope = pd.read_csv(SCOPE)
    kept = sorted(scope.loc[scope.water_scope_included, "grid_id"])
    if len(areas) != 2899 or len(kept) != 2889:
        raise ValueError("Unexpected spatial scope")
    output = (
        ROOT
        / "outputs/reports/dataset/full_vegetation_source_audit_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    rows, masks, supports = [], {}, {}
    raw_count = 0
    bytes_checked = 0
    status = "started"
    failure_class = None
    pins_path = output / "source_pins.jsonl"
    try:
        with pins_path.open("x", encoding="utf-8") as pins:
            for ordinal, path in enumerate(paths, start=1):
                if time.monotonic() - begun >= 900:
                    raise TimeoutError("Local full-source audit window exhausted")
                relative = str(path.relative_to(ROOT))
                if digest(path) != baseline["metadata_and_sample_inputs_sha256"][relative]:
                    raise ValueError("Snapshot manifest differs from the prior inventory")
                manifest = json.loads(path.read_text(encoding="utf-8"))
                spec = manifest["contract"]
                cutoff = pd.Timestamp(spec["target"], tz="UTC")
                if cutoff.year not in range(2018, 2024):
                    raise ValueError("Unexpected source period")
                if (
                    spec["source"] != "LANDSAT/LC08/C02/T1_L2"
                    or spec["windows"] != [30, 60]
                    or manifest["final_test_accessed"] is not False
                    or manifest["historical_availability_verified"] is not False
                ):
                    raise ValueError("Source role or scope changed")
                if parts_sha != spec["parts_sha256"]:
                    raise ValueError("AOI identity differs")
                scientific = {
                    "qa_excluded_bits": [0, 1, 2, 3, 4, 5, 7],
                    "qa_radsat_zero": True,
                    "reflectance_scale": 0.0000275,
                    "reflectance_offset": -0.2,
                    "crs": "EPSG:6933",
                    "scale_m": 30,
                    "source_window": "[T-window,T); historical release unknown",
                    **code_pins,
                }
                if any(spec.get(name) != value for name, value in scientific.items()):
                    raise ValueError("Scientific source contract differs")
                table = (ROOT / manifest["table"]).resolve()
                if table.parent != path.parent.resolve():
                    raise ValueError("Unexpected table path")
                raw_table = table.read_bytes()
                if hashlib.sha256(raw_table).hexdigest() != manifest["table_sha256"]:
                    raise ValueError("Snapshot table bytes changed")
                frame = pd.read_csv(io.BytesIO(raw_table))
                if len(frame) != manifest["rows"]:
                    raise ValueError("Declared row count differs")
                tables = check_table(frame, cutoff, areas)
                pins.write(json.dumps({"path": relative, "sha256": digest(path)}) + "\n")
                pins.write(
                    json.dumps({"path": manifest["table"], "sha256": manifest["table_sha256"]})
                    + "\n"
                )
                seen = set()
                for name, expected_sha in manifest["raw_sha256"].items():
                    if time.monotonic() - begun >= 900:
                        raise TimeoutError("Local raw-source audit window exhausted")
                    raw_path = (ROOT / name).resolve()
                    expected_parent = (
                        ROOT / "data/raw/vegetation/full_grid_v1" / path.parent.name
                    ).resolve()
                    if raw_path.parent != expected_parent:
                        raise ValueError("Raw source path escaped its snapshot")
                    raw_bytes = raw_path.read_bytes()
                    if hashlib.sha256(raw_bytes).hexdigest() != expected_sha:
                        raise ValueError("Raw shard bytes changed")
                    raw = json.loads(raw_bytes)
                    keys = check_raw_shard(raw, spec, tables, areas, raw_path.name)
                    if seen & keys:
                        raise ValueError("Raw batches overlap")
                    seen.update(keys)
                    pins.write(json.dumps({"path": name, "sha256": expected_sha}) + "\n")
                    bytes_checked += len(raw_bytes)
                    raw_count += 1
                if len(seen) != len(frame):
                    raise ValueError("Raw batches do not cover the whole table")
                good, coverage = {}, {}
                for days, part in tables.items():
                    source_good = np.isfinite(part.ndmi_median_mean) & part.support_to_aoi_ratio.gt(
                        0
                    )
                    good[days] = source_good.reindex(kept).to_numpy()
                    coverage[days] = part.support_to_aoi_ratio.reindex(kept).to_numpy()
                    rows.append(
                        {
                            "cutoff": cutoff.isoformat(),
                            "window_days": days,
                            "source_cells": len(part),
                            "scope_cells": len(kept),
                            "finite_NDMI_positive_support_scope_cells": int(good[days].sum()),
                            "support_at_least_0p5_scope_cells": int((coverage[days] >= 0.5).sum()),
                            "support_at_least_0p8_scope_cells": int((coverage[days] >= 0.8).sum()),
                            "support_at_least_0p95_scope_cells": int(
                                (coverage[days] >= 0.95).sum()
                            ),
                            "support_above_one_count": int(
                                part.support_to_aoi_ratio.gt(1 + 1e-7).sum()
                            ),
                        }
                    )
                masks[cutoff] = good[30] & good[60]
                supports[cutoff] = coverage
                bytes_checked += len(raw_table)
                if ordinal % 10 == 0:
                    print("Dogrulanan tarih:", ordinal, "/ 355; son:", cutoff.date(), flush=True)
        dates = sorted(masks)
        schedule = {
            pd.Timestamp(f"{year}-{month:02d}-{day:02d}", tz="UTC")
            for year in range(2018, 2024)
            for month in range(1, 13)
            for day in (1, 8, 15, 22, 29)
            if day <= calendar.monthrange(year, month)[1]
        }
        if set(dates) != schedule:
            raise ValueError("Cached cutoffs do not cover the declared calendar")
        pairs = []
        for issue in dates:
            index = bisect.bisect_left(dates, issue + timedelta(days=30))
            if index == len(dates):
                continue
            target = dates[index]
            pair = {
                "issue_cutoff": issue.isoformat(),
                "future_cutoff": target.isoformat(),
                "future_window_start": (target - timedelta(days=30)).isoformat(),
                "lead_days": (target - issue).days,
                "target_window_days": 30,
                "input_target_time_overlap_days": 0,
                "crosses_calendar_year": issue.year != target.year,
                "target_selected_by_QA_or_outcome": False,
                "target_accepted": False,
            }
            # Calendar endpoints are fixed before looking at QA. Thresholds below
            # are sensitivity counts only; no rows or labels are created/excluded.
            target_good = next(
                row
                for row in rows
                if row["cutoff"] == target.isoformat() and row["window_days"] == 30
            )
            pair["future_finite_NDMI_positive_support_cells"] = target_good[
                "finite_NDMI_positive_support_scope_cells"
            ]
            for fraction, label in [(0, "positive"), (0.5, "0p5"), (0.8, "0p8"), (0.95, "0p95")]:
                future = (
                    supports[target][30] > 0 if fraction == 0 else supports[target][30] >= fraction
                )
                inputs = masks[issue]
                if fraction:
                    inputs = (
                        inputs
                        & (supports[issue][30] >= fraction)
                        & (supports[issue][60] >= fraction)
                    )
                pair["input_future_support_" + label + "_cells"] = int((inputs & future).sum())
            pairs.append(pair)
        pd.DataFrame(rows).to_parquet(output / "snapshot_checks.parquet", index=False)
        pd.DataFrame(pairs).to_parquet(output / "future_calendar_proposal.parquet", index=False)
        status = "all_355_sources_and_raw_integrals_checked_no_targets_admitted"
    except (Exception, KeyboardInterrupt) as error:
        status = "stopped_before_full_source_acceptance"
        failure_class = type(error).__name__
        raise
    finally:
        receipt = {
            "version": "full_vegetation_source_audit_v1",
            "created_at_utc": datetime.now(UTC).isoformat(),
            "producer_sha256": digest(Path(__file__)),
            "integrity_helper_sha256": digest(
                ROOT / "src/wildfire_risk_prediction/vegetation_source_integrity.py"
            ),
            "prior_inventory_sha256": digest(BASELINE),
            "status": status,
            "failure_class": failure_class,
            "snapshot_windows_completed": len(rows),
            "snapshot_dates_completed": len(masks),
            "raw_shards_checked": raw_count,
            "raw_and_table_bytes_checked": bytes_checked,
            "source_rows_checked": sum(row["source_cells"] for row in rows),
            "scope_cell_window_rows_checked": sum(row["scope_cells"] for row in rows),
            "source_pins_sha256": digest(pins_path),
            "elapsed_seconds": time.monotonic() - begun,
            "source_reduction_or_download_performed": False,
            "historical_availability_proven": False,
            "per_pixel_image_identity_proven": False,
            "new_labels_model_fit_scoring_or_final_merge": False,
            "2024_or_2025_scientific_values_opened": False,
        }
        if status.startswith("all_355"):
            receipt["artifacts"] = {
                name: digest(output / name)
                for name in ["snapshot_checks.parquet", "future_calendar_proposal.parquet"]
            }
        write_json(output / "readback.json", receipt)
        print("Sonuc klasoru:", output.relative_to(ROOT), flush=True)
        print(status, flush=True)


if __name__ == "__main__":
    main()
