"""Bounded 2024 local-method diagnostic; separate from existing training features."""

import importlib.util
import json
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
from shapely.geometry import shape

from wildfire_risk_prediction import landsat_local_pilot as local
from wildfire_risk_prediction import landsat_transfer_guard as guard
from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
OUTPUT = BASE / "four_cell_2024_continuation_v1"
FIRST = BASE / "four_cell_2024_diagnostic_v1/20261208T131616Z_2cc8ad64"
FIRST_SHA = "4dda66e382dea36a2bdf9d5c67ccd200b8f8f7ff035875432581c80f1a4cc7e9"
PROPOSAL = ROOT / "configs/landsat_four_cell_2024_diagnostic_proposal_v1.json"
PROPOSAL_SHA = "93553a9b4c518e8f34ef3b352f68bbfa5ffab83c8ab5a107490e38b2129be72a"
PREVIOUS = BASE / "landsat_manual_continuation_v2/20261208T122339Z_46c06292"
PRIOR_SHA = "37919e565b2ab0fc93d9130d65f552aa59bbf5a0b4a1d012a76e2bc2151fcafa"
FROZEN = ROOT / "scripts/quality/run_landsat_spatial_compatibility.py"
spec = importlib.util.spec_from_file_location("frozen_2022_math", FROZEN)
frozen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(frozen)
save = frozen.save


def summarize(grid, days, scenes, arrays, weights, target):
    chosen = [
        s
        for s in scenes
        if target - timedelta(days=days) <= datetime.fromisoformat(s["datetime"]) < target
    ]
    local.require(chosen, "no_scene_in_window")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        med = [
            np.nanmedian(np.stack([arrays[s["id"]][i] for s in chosen]), axis=0) for i in range(2)
        ]
    valid = np.isfinite(med[0]) & np.isfinite(med[1])
    area = float(weights[valid].sum())
    row = dict(
        grid_id=grid,
        window_days=days,
        snapshot_cutoff_utc=target.isoformat(),
        scenes=len(chosen),
        local_support_m2=area,
        aoi_area_m2=float(weights.sum()),
        support_fraction=area / float(weights.sum()),
        processing_role="separate_local_method_diagnostic",
        feature_admitted=False,
    )
    for key, a in zip(("ndvi", "ndmi"), med, strict=True):
        row["local_" + key] = float(np.sum(a[valid] * weights[valid]) / area) if area else None
    return row


def inputs():
    local.require(digest(PROPOSAL) == PROPOSAL_SHA, "proposal_identity")
    proposal = json.loads(PROPOSAL.read_bytes())
    local.require(digest(PREVIOUS / "readback.json") == PRIOR_SHA, "prior_receipt")
    prior = json.loads((PREVIOUS / "readback.json").read_bytes())
    geometry = ROOT / "data/interim/grid_aoi_parts.geojson"
    original = BASE / "landsat_spatial_compatibility_v1/20261207T170935Z_314a5a00/readback.json"
    original_report = json.loads(original.read_bytes())
    local.require(digest(original) == prior["previous_readback_sha256"], "original_receipt")
    local.require(
        digest(geometry) == original_report["input_sha256"][geometry.relative_to(ROOT).as_posix()],
        "geometry_identity",
    )
    paths = [
        PROPOSAL,
        PREVIOUS / "readback.json",
        original,
        geometry,
        FROZEN,
        Path(local.__file__),
        Path(guard.__file__),
        Path(__file__),
    ]
    for grid in proposal["grid_ids"]:
        for name in ("weights.npz", "grid.json"):
            path = PREVIOUS / grid / name
            local.require(
                digest(path) == prior["artifact_sha256"][f"{grid}/{name}"], "retained_grid"
            )
            paths.append(path)
    return proposal, geometry, {p.relative_to(ROOT).as_posix(): digest(p) for p in paths}


def work(out):
    proposal, geometry, pins = inputs()
    local.require(digest(FIRST / "readback.json") == FIRST_SHA, "first_receipt")
    first = json.loads((FIRST / "readback.json").read_bytes())
    local.require(first["stop_code"] == "remote_connection_failure", "connection_only_resume")
    for name, sha in first["artifact_sha256"].items():
        local.require(digest(FIRST / name) == sha, "retained_partial_identity")
        pins[(FIRST / name).relative_to(ROOT).as_posix()] = sha
    pins[(FIRST / "readback.json").relative_to(ROOT).as_posix()] = FIRST_SHA
    decision = json.loads((out / "execution.json").read_bytes())
    local.require(
        decision["proposal_sha256"] == PROPOSAL_SHA and decision["execute_authorized"],
        "execution_contract",
    )
    local.require(
        all(decision[k] == proposal[k] for k in ("max_seconds", "max_body_bytes", "max_requests")),
        "limits",
    )
    features = {
        f["properties"]["grid_id"]: shape(f["geometry"])
        for f in json.loads(geometry.read_bytes())["features"]
    }
    target = datetime(2024, 7, 1, tzinfo=UTC)
    http = guard.GuardedBudgetHTTP(decision, out)
    catalogs, summaries, complete = {}, [], []
    proxy, stop = None, None
    try:
        catalogs = json.loads((FIRST / "public_catalogs.json").read_bytes())
        save(out / "public_catalogs.json", catalogs)
        unique = {s["id"]: s for rows in catalogs.values() for s in rows}
        local.require(len(unique) <= proposal["max_unique_scenes"], "unique_scene_limit")
        proxy = guard.GuardedProcessProxy(
            http,
            sorted(
                {
                    url
                    for grid, scenes in catalogs.items()
                    for s in scenes
                    if not (FIRST / grid / (s["id"] + ".npz")).exists()
                    for url in s["assets"].values()
                }
            ),
        )
        for grid in proposal["grid_ids"]:
            folder = out / grid
            folder.mkdir()
            for name in ("weights.npz", "grid.json"):
                shutil.copyfile(PREVIOUS / grid / name, folder / name)
            affine = Affine(*json.loads((folder / "grid.json").read_bytes())["affine"])
            with np.load(folder / "weights.npz", allow_pickle=False) as z:
                weights = z["area_m2"]
            arrays = {}
            with rasterio.Env(
                GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
                GDAL_HTTP_MAX_RETRY=0,
                GDAL_HTTP_TIMEOUT=20,
                CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif",
                VSI_CACHE="FALSE",
            ):
                for s in catalogs[grid]:
                    http.check_time_only()
                    old_file = FIRST / grid / (s["id"] + ".npz")
                    if old_file.is_file():
                        shutil.copyfile(old_file, folder / old_file.name)
                        with np.load(old_file, allow_pickle=False) as z:
                            arrays[s["id"]] = (z["ndvi"], z["ndmi"])
                    else:
                        arrays[s["id"]] = frozen.read_scene(
                            s, features[grid], affine, weights, proxy, folder
                        )
                    complete.append(f"{grid}/{s['id']}.npz")
                    print("Scene completed", grid, s["id"], flush=True)
            for days in proposal["windows_days"]:
                summaries.append(summarize(grid, days, catalogs[grid], arrays, weights, target))
                save(out / "summaries.json", summaries)
    except Exception as exc:
        stop = str(exc) if isinstance(exc, local.PilotStop) else type(exc).__name__
    finally:
        if proxy:
            proxy.close()
            stop = proxy.last_stop or stop
        local.require(
            all(digest(ROOT / name) == sha for name, sha in pins.items()), "input_closure"
        )
        save(
            out / "readback.json",
            dict(
                status="eight_2024_local_diagnostic_windows_complete"
                if len(summaries) == 8 and stop is None
                else "stopped_partial_no_feature_admission",
                stop_code=stop,
                analysis_date="2026-12-08",
                elapsed_seconds=(datetime.now(UTC) - http.start).total_seconds(),
                body_bytes=http.bytes,
                HTTP_attempts=http.requests,
                summary_count=len(summaries),
                catalog_cells=len(catalogs),
                complete_scene_arrays=complete,
                input_sha256=pins,
                training_or_scoring_or_full_2024_or_feature_admission_or_final_merge=False,
                artifact_sha256={
                    p.relative_to(out).as_posix(): digest(p)
                    for p in out.rglob("*")
                    if p.is_file() and p.name not in ("readback.json", "child.log")
                },
            ),
        )
        print("Complete windows", len(summaries), "Stop", stop, flush=True)


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--worker":
        out = Path(sys.argv[2]).resolve()
        local.require(out.is_relative_to(OUTPUT), "scope")
        work(out)
        return
    local.require(len(sys.argv) == 1, "arguments")
    proposal, _, _ = inputs()
    out = OUTPUT / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    out.mkdir(parents=True)
    save(
        out / "execution.json",
        dict(
            execute_authorized=True,
            decision_date="2026-12-08",
            decision_source="user_continue_after_specific_four_cell_2024_recommendation",
            proposal_sha256=PROPOSAL_SHA,
            original_probe_start_utc=json.loads((FIRST / "execution.json").read_bytes())[
                "original_probe_start_utc"
            ],
            prior_probe_body_bytes=json.loads((FIRST / "readback.json").read_bytes())["body_bytes"],
            prior_probe_request_attempts=json.loads((FIRST / "readback.json").read_bytes())[
                "HTTP_attempts"
            ],
            **{k: proposal[k] for k in ("max_seconds", "max_body_bytes", "max_requests")},
        ),
    )
    print(out.relative_to(ROOT).as_posix(), flush=True)
    with (out / "child.log").open("w", encoding="utf-8") as log:
        try:
            child = subprocess.run(
                [sys.executable, str(Path(__file__)), "--worker", str(out)],
                cwd=ROOT,
                stdout=log,
                stderr=log,
                timeout=max(
                    1,
                    900
                    - (
                        datetime.now(UTC)
                        - datetime.fromisoformat(
                            json.loads((FIRST / "execution.json").read_bytes())[
                                "original_probe_start_utc"
                            ]
                        )
                    ).total_seconds(),
                ),
                check=False,
            )
            result = dict(status="child_exited", returncode=child.returncode)
        except subprocess.TimeoutExpired:
            result = dict(status="900_second_deadline_outputs_retained")
    save(
        out / "launcher_receipt.json",
        {**result, "closed_child_log_sha256": digest(out / "child.log")},
    )
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
