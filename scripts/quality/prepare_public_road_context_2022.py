"""Prepare a dated spatial candidate table without joining any daily training data."""

import json
import time
import warnings
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import geopandas as gpd
import pandas as pd
import pyogrio

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.mapped_road_context import (
    cell_road_context,
    clip_mapped_ways,
    read_mapped_highway_ways,
)
from wildfire_risk_prediction.public_road_archive import pbf_header, write_json

ROOT = Path(__file__).resolve().parents[2]
RUN = (
    ROOT / "outputs/reports/dataset/public_road_archive_2022_download_v1/20261208T230852Z_d5a8f589"
)
FILE_SHA = "75bfb785073c301c116dd54061294c7871041df1b742e2696fb398130b81880b"
PARTS = "data/interim/grid_aoi_parts.geojson"
SCOPE = "outputs/reports/dataset/water_scope_v1/20261014T185242Z_f2e469bd/grid_water_scope.csv"
PINS = {
    PARTS: "f589f6027d28ce1911d080763e195062dcaaf4e9567fb4072d14c454bf28a2f9",
    SCOPE: "5ab988c0b59a51a92763187359bb84588929f95926d827d6e5d177a8aa329946",
}


def main():
    started = time.monotonic()
    source = RUN / "turkey-220101.osm.pbf"
    state = json.loads((RUN / "state.json").read_text(encoding="utf-8"))
    if state["status"] != "archive_received_not_feature_acceptance" or digest(source) != FILE_SHA:
        raise ValueError("Verified source archive changed")
    for name, sha in PINS.items():
        if digest(ROOT / name) != sha:
            raise ValueError("Pinned spatial scope changed")
    with source.open("rb") as stream:
        header = pbf_header(stream.read(65536))
    parts = gpd.read_file(ROOT / PARTS).to_crs(4326)
    scope = pd.read_csv(ROOT / SCOPE)
    cells = parts.merge(
        scope[["grid_id", "water_scope_included"]], on="grid_id", validate="one_to_one"
    )
    cells = cells[cells.water_scope_included].sort_values("grid_id").reset_index(drop=True)
    if len(cells) != 2889 or len(parts) != 2899:
        raise ValueError("Unexpected spatial scope")
    output = (
        ROOT
        / "outputs/reports/dataset/public_road_context_2022_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    temporary = output / "parser_temporary"
    temporary.mkdir()
    print("Yol cizgileri ulke arsivinden yerelde okunuyor.", flush=True)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        roads = read_mapped_highway_ways(source, temporary)
    if caught:
        raise ValueError("OSM parser warnings require review; raw warning text not logged")
    country_count = len(roads)
    print(
        "Ulke okuma tamamlandi; yol kaydi:",
        country_count,
        "; saniye:",
        round(time.monotonic() - started, 1),
        flush=True,
    )
    if roads.crs.to_epsg() != 4326 or roads.osm_id.isna().any() or roads.osm_id.duplicated().any():
        raise ValueError("Unexpected source CRS or way identity")
    if not roads.is_valid.all() or roads.geometry.is_empty.any():
        raise ValueError("Invalid or empty parsed way")
    domain = parts.geometry.union_all()
    print("AOI siniri hazir; hizlandirilmis yerel kesim basliyor.", flush=True)
    roads, clipping = clip_mapped_ways(roads, domain)
    roads.to_parquet(output / "mapped_highway_ways.parquet", index=False)
    print("Calisma alaninda haritalanmis cizgi:", len(roads), flush=True)
    features = cell_road_context(roads, cells, header["replication_timestamp_utc"])
    features.to_parquet(output / "cell_road_context.parquet", index=False)
    result = {
        "created_at_utc": datetime.now(UTC).isoformat(),
        "producer_sha256": digest(Path(__file__)),
        "helper_sha256": digest(ROOT / "src/wildfire_risk_prediction/mapped_road_context.py"),
        "source_archive_sha256": FILE_SHA,
        "source_state_sha256": digest(RUN / "state.json"),
        "spatial_input_pins": PINS,
        "snapshot_utc": header["replication_timestamp_utc"],
        "country_mapped_way_count": country_count,
        "aoi_mapped_way_count": len(roads),
        "clipping": clipping,
        "retained_cells": len(features),
        "cells_with_mapped_lines": int((features.mapped_highway_length_km > 0).sum()),
        "zero_mapped_line_cells": int((features.mapped_highway_length_km == 0).sum()),
        "length_km_range": [
            float(features.mapped_highway_length_km.min()),
            float(features.mapped_highway_length_km.max()),
        ],
        "density_km_per_km2_range": [
            float(features.mapped_highway_density_km_per_km2.min()),
            float(features.mapped_highway_density_km_per_km2.max()),
        ],
        "parser_warning_count": len(caught),
        "pyogrio_version": pyogrio.__version__,
        "gdal_version": pyogrio.__gdal_version_string__,
        "artifact_pins": {
            name: digest(output / name)
            for name in ["mapped_highway_ways.parquet", "cell_road_context.parquet"]
        },
        "elapsed_seconds": time.monotonic() - started,
        "limits": [
            "GDAL non-area highway ways only; not full historical relation semantics",
            "2022-01-01 21:21:26Z source is not the old planned snapshot dates",
            "Boundary roads can contribute to adjacent cells; cell sums are not regional totals",
            "OSM edits, map completeness, traffic and physical road absence not validated",
            "Retrospective candidate only; operational availability and year assignment unaccepted",
        ],
        "labels_training_daily_join_or_final_merge": False,
    }
    write_json(output / "readback.json", result)
    print("Sonuc klasoru:", output.relative_to(ROOT), flush=True)
    print("PASS mapped_road_context_candidate; hucre:", len(features), flush=True)


if __name__ == "__main__":
    main()
