"""Verify every PBF compression stream without decoding personal/content fields."""

import json
import struct
import zlib
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.public_road_archive import fields, pbf_header, write_json

ROOT = Path(__file__).resolve().parents[2]
RUN = (
    ROOT / "outputs/reports/dataset/public_road_archive_2022_download_v1/20261208T230852Z_d5a8f589"
)
SHA = "75bfb785073c301c116dd54061294c7871041df1b742e2696fb398130b81880b"


def compression_audit(path):
    blocks = 0
    unpacked_bytes = 0
    with Path(path).open("rb") as stream:
        while prefix := stream.read(4):
            if len(prefix) != 4:
                raise ValueError("Truncated block prefix")
            header_size = struct.unpack(">I", prefix)[0]
            if not 0 < header_size <= 65536:
                raise ValueError("Invalid block header size")
            header = fields(stream.read(header_size))
            blob = stream.read(header[3][0])
            if len(blob) != header[3][0]:
                raise ValueError("Truncated data blob")
            values = fields(blob)
            if 1 in values:
                data = values[1][0]
            elif 3 in values:
                decoder = zlib.decompressobj()
                data = decoder.decompress(values[3][0], 32 * 1024**2 + 1)
                if not decoder.eof or decoder.unused_data or len(data) > 32 * 1024**2:
                    raise ValueError("Invalid compressed payload boundary")
                if len(data) != values[2][0]:
                    raise ValueError("Uncompressed length mismatch")
            else:
                raise ValueError("Unsupported compression")
            unpacked_bytes += len(data)
            blocks += 1
    return {
        "all_compression_streams_checked": True,
        "blocks": blocks,
        "uncompressed_bytes": unpacked_bytes,
        "OSM_user_fields_or_tags_decoded": False,
    }


def main():
    source = RUN / "turkey-220101.osm.pbf"
    if digest(source) != SHA:
        raise ValueError("Archive byte identity changed")
    state = json.loads((RUN / "state.json").read_text(encoding="utf-8"))
    if state["status"] != "archive_received_not_feature_acceptance":
        raise ValueError("Archive transfer did not finish")
    result = compression_audit(source)
    if result["blocks"] != state["pbf_framing"]["pbf_blocks"]:
        raise ValueError("Compression/framing count mismatch")
    with source.open("rb") as stream:
        header = pbf_header(stream.read(65536))
    output = (
        ROOT
        / "outputs/reports/dataset/public_road_archive_2022_audit_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    result.update(
        {
            "producer_sha256": digest(Path(__file__)),
            "archive_sha256": SHA,
            "source_state_sha256": digest(RUN / "state.json"),
            "osm_header": header,
            "archive_is_physical_ground_truth_or_final_features": False,
        }
    )
    write_json(output / "readback.json", result)
    print(json.dumps({"output": str(output.relative_to(ROOT)), **result}))


if __name__ == "__main__":
    main()
