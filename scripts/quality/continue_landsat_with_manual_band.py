"""Continue the same sample using the independently verified local NIR replacement."""

import csv
import importlib.util
import json
import math
import shutil
import subprocess
import sys
import warnings
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

import numpy as np
import rasterio
from affine import Affine
from pyproj import Transformer
from shapely.geometry import box, shape
from shapely.ops import transform

from wildfire_risk_prediction import landsat_local_pilot as local
from wildfire_risk_prediction import landsat_transfer_guard as guard
from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
PREVIOUS = BASE / "landsat_spatial_compatibility_v1/20261207T170935Z_314a5a00"
PRIOR_SHA = "02ddb86f4748714fecda33d394d664abb42cc1b8a5c9ceeb609bf9b1cace1027"
OUTPUT = BASE / "landsat_manual_continuation_v1"
LAST = BASE / "landsat_spatial_continuation_v1/20261207T234343Z_fa71c39d"
LAST_SHA = "125fc488e5210dcd1805abbae814533cb7f4bf2d74e89087b67bc67ee2827b2f"
BAND_REVIEW = BASE / "manual_landsat_band_review_v1/20261208T121711Z_7b483653/readback.json"
BAND_REVIEW_SHA = "ee90ba1b5a81c7dcfdce00bb9c573bc73c04a8966fe7ca373cf0c40cc1f687f5"


def verify_recovery():
    local.require(digest(LAST / "readback.json") == LAST_SHA, "latest_counter_receipt")
    last = json.loads((LAST / "readback.json").read_bytes())
    local.require(digest(BAND_REVIEW) == BAND_REVIEW_SHA, "manual_review_identity")
    review = json.loads(BAND_REVIEW.read_bytes())
    band = ROOT / review["local_band"]
    local.require(digest(band) == review["band_sha256"], "manual_band_identity")
    return last, review, band


class LocalBandProxy:
    """Only one pinned asset can resolve locally; every other asset uses the guard."""

    def __init__(self, remote, href, band):
        self.remote, self.href, self.band = remote, href, band

    def url(self, href):
        return str(self.band) if href == self.href else self.remote.url(href)

    @property
    def last_stop(self):
        return self.remote.last_stop

    def close(self):
        self.remote.close()


OLD_SCRIPT = ROOT / "scripts/quality/run_landsat_spatial_compatibility.py"
spec = importlib.util.spec_from_file_location("frozen_spatial", OLD_SCRIPT)
frozen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(frozen)
save = frozen.save


def verify_previous():
    local.require(digest(PREVIOUS / "readback.json") == PRIOR_SHA, "prior_readback_identity")
    report = json.loads((PREVIOUS / "readback.json").read_bytes())
    for name, sha in report["input_sha256"].items():
        local.require(digest(ROOT / name) == sha, "prior_input_identity")
    for name, sha in report["artifact_sha256"].items():
        local.require(digest(PREVIOUS / name) == sha, "prior_artifact_identity")
    launcher = json.loads((PREVIOUS / "launcher_receipt.json").read_bytes())
    local.require(
        launcher["closed_child_log_sha256"] == digest(PREVIOUS / "child.log"), "prior_log_identity"
    )
    return report


def prepare():
    verify_previous()
    last, review, band = verify_recovery()
    catalogs = json.loads((PREVIOUS / "public_catalogs.json").read_bytes())
    remaining, retained = {}, {}
    for grid, scenes in catalogs.items():
        retained[grid], remaining[grid] = [], []
        for scene in scenes:
            file = PREVIOUS / grid / (scene["id"] + ".npz")
            target = retained if file.is_file() else remaining
            target[grid].append(scene["id"])
    out = OUTPUT / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    out.mkdir(parents=True, exist_ok=False)
    plan = {
        "decision_date": "2026-12-08",
        "decision_source": "user_2026_12_08_continue_same_sample_after_manual_recovery",
        "execute_authorized": True,
        "previous_readback_sha256": PRIOR_SHA,
        "previous_run": PREVIOUS.relative_to(ROOT).as_posix(),
        "previous_elapsed_seconds": last["summed_probe_elapsed_seconds_excluding_authorized_pause"],
        "last_counter_receipt_sha256": LAST_SHA,
        "manual_review_sha256": BAND_REVIEW_SHA,
        "local_band": review["local_band"],
        "local_band_sha256": review["band_sha256"],
        "max_seconds": 770,
        "max_body_bytes": 268435456,
        "max_requests": 2048,
        "prior_probe_body_bytes": last["cumulative_body_bytes"],
        "prior_probe_request_attempts": last["cumulative_HTTP_attempts"],
        "retained_scene_arrays": retained,
        "remaining_scene_arrays": remaining,
        "catalog_sha256": digest(PREVIOUS / "public_catalogs.json"),
        "new_catalog_query_or_new_year_or_new_training": False,
        "feature_admission_or_equivalence_or_final_merge": False,
        "code_sha256": {
            p.relative_to(ROOT).as_posix(): digest(p)
            for p in (
                Path(__file__),
                OLD_SCRIPT,
                Path(local.__file__),
                Path(guard.__file__),
            )
        },
    }
    save(out / "plan.json", plan)
    print(out.relative_to(ROOT).as_posix(), flush=True)


def grid_arrays(out, grid, geo):
    folder = out / grid
    folder.mkdir()
    old = PREVIOUS / grid
    if (old / "weights.npz").is_file():
        for name in ("weights.npz", "grid.json"):
            shutil.copyfile(old / name, folder / name)
        info = json.loads((folder / "grid.json").read_bytes())
        with np.load(folder / "weights.npz", allow_pickle=False) as archive:
            weights = archive["area_m2"]
        return folder, Affine(*info["affine"]), weights
    projected = transform(Transformer.from_crs(4326, 6933, always_xy=True).transform, geo)
    x0, y0, x1, y1 = projected.bounds
    left, top = math.floor(x0 / 30) * 30, math.ceil(y1 / 30) * 30
    width, height = math.ceil((x1 - left) / 30), math.ceil((top - y0) / 30)
    affine = Affine(30, 0, left, 0, -30, top)
    weights = np.array(
        [
            [
                projected.intersection(
                    box(left + c * 30, top - (r + 1) * 30, left + (c + 1) * 30, top - r * 30)
                ).area
                for c in range(width)
            ]
            for r in range(height)
        ]
    )
    np.savez_compressed(folder / "weights.npz", area_m2=weights)
    save(
        folder / "grid.json",
        {
            "affine": list(affine)[:6],
            "AOI_area_m2": projected.area,
            "crs": "EPSG:6933",
            "shape": list(weights.shape),
        },
    )
    return folder, affine, weights


def work(out):
    plan = json.loads((out / "plan.json").read_bytes())
    local.require(plan["execute_authorized"] is True, "execution_not_authorized")
    for name, sha in plan["code_sha256"].items():
        local.require(digest(ROOT / name) == sha, "prepared_code_changed")
    verify_previous()
    last, review, band = verify_recovery()
    local.require(
        plan["prior_probe_body_bytes"] == last["cumulative_body_bytes"]
        and plan["prior_probe_request_attempts"] == last["cumulative_HTTP_attempts"]
        and plan["max_seconds"] == 770
        and plan["max_body_bytes"] == 268435456
        and plan["max_requests"] == 2048,
        "unchanged_cumulative_limits",
    )
    proposal = json.loads(frozen.PROPOSAL.read_bytes())
    catalogs = json.loads((PREVIOUS / "public_catalogs.json").read_bytes())
    local.require(
        digest(PREVIOUS / "public_catalogs.json") == plan["catalog_sha256"], "catalog_changed"
    )
    geometry = json.loads((ROOT / "data/interim/grid_aoi_parts.geojson").read_bytes())
    features = {f["properties"]["grid_id"]: shape(f["geometry"]) for f in geometry["features"]}
    ref = ROOT / "data/interim/vegetation/full_grid_v1/2022-07-01_b64/snapshots.csv"
    with ref.open(encoding="utf-8-sig", newline="") as file:
        reference = {(r["grid_id"], int(r["window_days"])): r for r in csv.DictReader(file)}
    decision = {**plan, "original_probe_start_utc": datetime.now(UTC).isoformat()}
    save(out / "execution.json", decision)
    http = guard.GuardedBudgetHTTP(decision, out)
    stop, proxy, summaries, reused, downloaded = None, None, [], [], []
    local_href = next(
        s["assets"]["nir08"]
        for rows in catalogs.values()
        for s in rows
        if s["id"] == review["scene"]
    )
    try:
        remaining_assets = sorted(
            {
                url
                for grid, rows in catalogs.items()
                for scene in rows
                if scene["id"] in plan["remaining_scene_arrays"][grid]
                for url in scene["assets"].values()
                if url != local_href
            }
        )
        proxy = LocalBandProxy(guard.GuardedProcessProxy(http, remaining_assets), local_href, band)
        target = datetime(2022, 7, 1, tzinfo=UTC)
        for sample in proposal["samples"]:
            http.check_time_only()
            grid = sample["grid_id"]
            folder, affine, weights = grid_arrays(out, grid, features[grid])
            arrays = {}
            with rasterio.Env(
                GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
                GDAL_HTTP_MAX_RETRY=0,
                GDAL_HTTP_TIMEOUT=20,
                CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif",
                VSI_CACHE="FALSE",
            ):
                for scene in catalogs[grid]:
                    http.check_time_only()
                    name = scene["id"] + ".npz"
                    if scene["id"] in plan["retained_scene_arrays"][grid]:
                        shutil.copyfile(PREVIOUS / grid / name, folder / name)
                        with np.load(folder / name, allow_pickle=False) as file:
                            arrays[scene["id"]] = (file["ndvi"], file["ndmi"])
                        reused.append(f"{grid}/{name}")
                    else:
                        arrays[scene["id"]] = frozen.read_scene(
                            scene, features[grid], affine, weights, proxy, folder
                        )
                        downloaded.append(f"{grid}/{name}")
                        print("Scene completed", sample["province"], scene["id"], flush=True)
            for days in (30, 60):
                chosen = [
                    s
                    for s in catalogs[grid]
                    if datetime.fromisoformat(s["datetime"]) >= target - timedelta(days=days)
                ]
                local.require(chosen, "no_scene_in_window")
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", RuntimeWarning)
                    medians = [
                        np.nanmedian(np.stack([arrays[s["id"]][i] for s in chosen]), axis=0)
                        for i in range(2)
                    ]
                valid = np.isfinite(medians[0]) & np.isfinite(medians[1])
                support = float(weights[valid].sum())
                old = reference[(grid, days)]
                row = {
                    "grid_id": grid,
                    "province": sample["province"],
                    "window_days": days,
                    "scenes": len(chosen),
                    "local_support_m2": support,
                    "old_support_m2": float(old["valid_area_m2"]),
                    "feature_admitted": False,
                }
                for i, field in enumerate(("ndvi", "ndmi")):
                    value = (
                        float((medians[i][valid] * weights[valid]).sum() / support)
                        if support
                        else None
                    )
                    row["local_" + field] = value
                    row["old_" + field] = float(old[field + "_median_mean"])
                    row[field + "_local_minus_old"] = (
                        value - row["old_" + field] if value is not None else None
                    )
                summaries.append(row)
                save(out / "summaries.json", summaries)
    except Exception as exc:
        stop = str(exc) if isinstance(exc, local.PilotStop) else type(exc).__name__
    finally:
        if proxy:
            proxy.close()
            stop = proxy.last_stop or stop
        verify_previous()
        verify_recovery()
        local.require(
            all(digest(ROOT / p) == h for p, h in plan["code_sha256"].items()), "code_closure"
        )
        status = (
            "eight_diagnostic_summaries_complete_equivalence_not_accepted"
            if stop is None and len(summaries) == 8
            else "stopped_partial_outputs_retained_no_feature_admission"
        )
        elapsed = (datetime.now(UTC) - http.start).total_seconds()
        save(
            out / "readback.json",
            {
                "status": status,
                "stop_code": stop,
                "analysis_date": "2026-12-08",
                "previous_readback_sha256": PRIOR_SHA,
                "last_counter_receipt_sha256": LAST_SHA,
                "manual_review_sha256": BAND_REVIEW_SHA,
                "local_band_sha256": review["band_sha256"],
                "browser_file_bytes_separate_from_automated_transfer_ledger": band.stat().st_size,
                "session_elapsed_seconds": elapsed,
                "summed_probe_elapsed_seconds_excluding_authorized_pause": last[
                    "summed_probe_elapsed_seconds_excluding_authorized_pause"
                ]
                + elapsed,
                "cumulative_body_bytes": http.bytes,
                "cumulative_HTTP_attempts": http.requests,
                "new_body_bytes": http.bytes - last["cumulative_body_bytes"],
                "new_HTTP_attempts": http.requests - last["cumulative_HTTP_attempts"],
                "reused_scene_arrays": reused,
                "new_scene_arrays": downloaded,
                "summary_count": len(summaries),
                "new_catalog_or_year": False,
                "feature_admission_or_model_prediction_or_final_merge": False,
                "artifact_sha256": {
                    p.relative_to(out).as_posix(): digest(p)
                    for p in out.rglob("*")
                    if p.is_file() and p.name not in ("readback.json", "child.log")
                },
            },
        )
        print(status, stop or "", flush=True)


def main():
    if sys.argv[1:] == ["--prepare"]:
        prepare()
        return
    local.require(len(sys.argv) == 3 and sys.argv[1] in ("--run", "--worker"), "arguments")
    out = Path(sys.argv[2]).resolve()
    local.require(out.is_relative_to(OUTPUT) and (out / "plan.json").is_file(), "output_scope")
    if sys.argv[1] == "--worker":
        work(out)
        return
    # A prepared decision is single-use: failures must not silently reset its time window.
    with (out / "started.json").open("x", encoding="utf-8") as file:
        json.dump({"started_utc": datetime.now(UTC).isoformat()}, file)
    with (out / "child.log").open("w", encoding="utf-8") as log:
        try:
            child = subprocess.run(
                [sys.executable, str(Path(__file__)), "--worker", str(out)],
                cwd=ROOT,
                stdout=log,
                stderr=log,
                timeout=770,
                check=False,
            )
            result = {"status": "child_exited", "returncode": child.returncode}
        except subprocess.TimeoutExpired:
            result = {"status": "770_second_deadline_outputs_retained"}
    result["closed_child_log_sha256"] = digest(out / "child.log")
    save(out / "launcher_receipt.json", result)
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
