"""Add the exact USGS scene to the two previously incomplete December windows."""

import argparse
from datetime import UTC, datetime
from hashlib import file_digest
from pathlib import Path
from shutil import copyfile
from uuid import uuid4

import numpy as np
import pandas as pd
from shapely.geometry import shape

from scripts.quality.audit_izmir_usgs_landsat import (
    BANDS,
    LocalRasters,
    grid_for,
    summarize,
    validate_local_product,
)
from scripts.quality.run_landsat_spatial_compatibility import read_scene, safe_scenes, save
from scripts.quality.verify_atlas_ndmi_december_provinces import (
    GEOMETRY_SHA,
    NEWER,
    ROOT,
    load,
    output_base,
    require,
    retained_satellite_arrays,
    scope_for,
)
from wildfire_risk_prediction.atlas_monthly_cells import USGS_CHECKSUM_ASSETS
from wildfire_risk_prediction.core_transfer import digest

PRODUCT = "LC08_L2SP_180034_20261123_20261202_02_T1"
SCENE = PRODUCT + "_SR"
COVERAGE = (
    "20261213T095842Z_5c4dfb81/coverage.json",
    "5d2a8567a1df32d02efe0308562f971b90741d7873b807b5cb26092883062a4c",
)
PRIOR = (
    "outputs/reports/dataset/atlas_ndmi_december_provinces_v1/20261210T104459Z_edb1f8e5/satellite.json",
    "18ee57ec46833da2c7d0f2109776e418b3d14616582fbb4504fde3ecece16146",
)


def copy_verified(source, destination, checksum):
    require(digest(source) == checksum, "archive_file_changed")
    copyfile(source, destination)
    require(digest(destination) == checksum, "copied_file_changed")


def asset_checksums(files):
    output = {}
    for key, path in files.items():
        with path.open("rb") as stream:
            output[key] = "1340" + file_digest(stream, "sha512").hexdigest()
    return output


def add_cell(root, name, geo, record, coverage, prior, files, checksums):
    folder = root / name
    folder.mkdir()
    source = coverage / name
    for filename, checksum in {
        "usgs_catalog.json": record["official_catalogue"]["sha256"],
        "mirror_catalog.json": record["mirror_catalogue"]["sha256"],
        "asset_heads.json": record["asset_heads_sha256"],
    }.items():
        copy_verified(source / filename, folder / filename, checksum)
    official = load(folder / "usgs_catalog.json")
    (item,) = [row for row in official["features"] if row["id"] == SCENE]
    require(record["missing_in_mirror"] == [SCENE], "unexpected_missing_scene")
    require(
        checksums == {key: item["assets"][key]["file:checksum"] for key in USGS_CHECKSUM_ASSETS},
        "USGS_asset_checksum_mismatch",
    )
    scene = validate_local_product(
        {p.name.removeprefix(PRODUCT + "_"): p for p in files.values()}, item, PRODUCT, geo
    )
    scene["id"] = SCENE
    affine, weights = grid_for(geo)
    read_scene(scene, geo, affine, weights, LocalRasters(), folder)

    cutouts = {f"{SCENE}.npz": digest(folder / f"{SCENE}.npz")}
    times = {
        scene_id: datetime.fromisoformat(value).astimezone(UTC).isoformat()
        for scene_id, value in record["selected_scene_timestamps"].items()
    }
    other_cutouts = record.get("raster_cutout_sha256", {})
    if name == "Izmir":
        old_folder, old_record = prior
        old_heads = load(old_folder / "asset_heads.json", old_record["asset_heads_sha256"])
        new_heads = load(folder / "asset_heads.json")
        rows = safe_scenes(load(folder / "mirror_catalog.json"), geo, NEWER)
        require({r["id"] for r in rows if r["id"] in times} == times.keys(), "mirror_scenes")
        for row in rows:
            if row["id"] not in times:
                continue
            for url in row["assets"].values():
                require(
                    all(
                        new_heads[url][field] == old_heads[url][field]
                        for field in (
                            "etag",
                            "content_length",
                            "storage_last_modified_utc",
                            "storage_created_utc",
                        )
                    ),
                    "cached_mirror_asset_changed",
                )
        source, other_cutouts = old_folder, old_record["raster_cutout_sha256"]
    for scene_id in times:
        filename = f"{scene_id}.npz"
        copy_verified(source / filename, folder / filename, other_cutouts[filename])
        cutouts[filename] = other_cutouts[filename]
    times[SCENE] = datetime.fromisoformat(item["properties"]["updated"]).astimezone(UTC).isoformat()
    record = record | {
        "official_supplement": {SCENE: checksums},
        "raster_cutout_sha256": cutouts,
        "selected_scene_timestamps": times,
        "observed_by_utc": datetime.now(UTC).isoformat(),
    }
    dated, replay_weights = retained_satellite_arrays(folder, record, NEWER, geo)
    windows, values = summarize(dated, replay_weights, pd.Series(dtype=float), reference=NEWER)
    footprints = {}
    for scene_id in times:
        with np.load(folder / f"{scene_id}.npz", allow_pickle=False) as arrays:
            valid = np.isfinite(arrays["ndvi"]) & np.isfinite(arrays["ndmi"])
        footprints[scene_id] = float(replay_weights[valid].sum() / replay_weights.sum())
    print(name, windows, flush=True)
    return record | {
        "windows": windows,
        "scene_valid_area_fraction": footprints,
        "values": values.to_dict() if values is not None else None,
        "status": "ready" if values is not None else "satellite_support_below_0p8",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--landsat-dir", type=Path, required=True)
    args = parser.parse_args()
    base = output_base(NEWER)
    source = base / COVERAGE[0]
    coverage = load(source, COVERAGE[1])
    prior_path = ROOT / PRIOR[0]
    prior = load(prior_path, PRIOR[1])
    require(
        coverage["coverage_only"] is True and coverage["reference_utc"] == NEWER.isoformat(),
        "coverage_identity",
    )
    layout = {key: suffix for key, (suffix, _) in BANDS.items()} | {"MTL.txt": "MTL.txt"}
    files = {key: args.landsat_dir / f"{PRODUCT}_{suffix}" for key, suffix in layout.items()}
    checksums = asset_checksums(files)
    scope = scope_for(NEWER)
    cells = {
        row["properties"]["grid_id"]: shape(row["geometry"])
        for row in load(ROOT / "data/interim/grid_aoi_parts.geojson", GEOMETRY_SHA)["features"]
    }
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8]
    out = base / stamp
    out.mkdir()
    results = {
        name: {"grid_id": grid, "status": "outside_supplement_scope"}
        for name, grid in scope.items()
    }
    for name in ("Izmir", "Mugla"):
        record = coverage["results"][name]
        require(record["grid_id"] == scope[name], "coverage_cell")
        results[name] = add_cell(
            out,
            name,
            cells[scope[name]],
            record,
            source.parent,
            (prior_path.parent / "Izmir", prior["results"]["Izmir"]),
            files,
            checksums,
        )
    require(asset_checksums(files) == checksums, "USGS_source_changed")
    path = out / "satellite.json"
    save(
        path,
        {
            "results": results,
            "coverage_only": False,
            "reference_utc": NEWER.isoformat(),
            "coverage_source_sha256": COVERAGE[1],
            "prior_izmir_source_sha256": PRIOR[1],
        },
    )
    print(path.relative_to(ROOT), digest(path), flush=True)


if __name__ == "__main__":
    main()
