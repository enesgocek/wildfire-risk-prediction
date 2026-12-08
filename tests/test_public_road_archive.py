"""OSM header, complete file framing and exact-range identity controls."""

import io
import struct
import zlib
from http.client import HTTPResponse
from types import SimpleNamespace
from unittest.mock import Mock

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import wildfire_risk_prediction.road_region_diagnostics as diagnostic
from wildfire_risk_prediction.public_road_archive import (
    ETAG,
    SIZE,
    pbf_header,
    validate_pbf_framing,
    validate_range,
)


def varint(number):
    result = bytearray()
    while number > 127:
        result.append((number & 127) | 128)
        number >>= 7
    result.append(number)
    return bytes(result)


def field(number, value):
    if isinstance(value, bytes):
        return varint((number << 3) | 2) + varint(len(value)) + value
    return varint(number << 3) + varint(value)


def block(kind, payload):
    header = field(1, kind) + field(3, len(payload))
    return struct.pack(">I", len(header)) + header + payload


def header_block():
    raw = field(4, b"OsmSchema-V0.6") + field(32, 1514764800)
    return block(b"OSMHeader", field(2, len(raw)) + field(3, zlib.compress(raw)))


def test_real_compressed_pbf_header_timestamp_not_filename_date():
    result = pbf_header(header_block())
    assert result["replication_timestamp_utc"] == "2018-01-01T00:00:00+00:00"
    assert result["required_features"] == ["OsmSchema-V0.6"]


@pytest.mark.parametrize("trim", [1, 4, 8])
def test_truncated_pbf_header_rejected(trim):
    with pytest.raises((ValueError, KeyError)):
        pbf_header(header_block()[:-trim])


def test_full_block_boundaries_and_truncated_blob(tmp_path):
    path = tmp_path / "sample.pbf"
    raw = header_block() + block(b"OSMData", b"synthetic payload")
    path.write_bytes(raw)
    assert validate_pbf_framing(path)["pbf_blocks"] == 2
    path.write_bytes(raw[:-1])
    with pytest.raises(ValueError, match="Truncated"):
        validate_pbf_framing(path)


@pytest.mark.parametrize("mutation", ["status", "range", "length", "etag", "encoding"])
def test_range_requires_exact_offset_size_and_unchanged_file(mutation):
    response = SimpleNamespace(
        status=206,
        headers={"Content-Range": f"bytes 0-99/{SIZE}", "Content-Length": "100", "ETag": ETAG},
    )
    validate_range(response, 0, 99)
    if mutation == "status":
        response.status = 200
    else:
        key = {
            "range": "Content-Range",
            "length": "Content-Length",
            "etag": "ETag",
            "encoding": "Content-Encoding",
        }[mutation]
        response.headers[key] = "gzip" if mutation == "encoding" else "wrong"
    with pytest.raises(ValueError):
        validate_range(response, 0, 99)


@pytest.mark.parametrize("truncated", [False, True])
def test_actual_http_chunk_decoder_distinguishes_complete_file_from_partial_body(
    tmp_path,
    monkeypatch,
    truncated,
):
    stream = io.BytesIO()
    names = ["osm_id", "osm_type", "tags", "edit_timestamp", "valid_to_timestamp", "geom"]
    pq.write_table(pa.table({name: ["synthetic"] for name in names}), stream)
    raw = stream.getvalue()
    if truncated:
        raw = raw[:-50]
    # Transport is properly terminated in both cases; Parquet completeness is separate.
    chunks = [raw[i : i + 137] for i in range(0, len(raw), 137)]
    wire = b"HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\n\r\n"
    wire += b"".join(f"{len(c):x}\r\n".encode() + c + b"\r\n" for c in chunks) + b"0\r\n\r\n"
    socket = SimpleNamespace(makefile=lambda *_: io.BytesIO(wire))
    response = HTTPResponse(socket)
    response.begin()
    opener = Mock()
    opener.open.return_value = response
    monkeypatch.setattr(diagnostic, "build_opener", lambda *_: opener)
    queue = Mock()
    diagnostic.classified_stream_worker(
        {"body": {}}, "synthetic-secret", tmp_path / "x.parquet", 100000, queue
    )
    result = queue.put.call_args.args[0]
    assert (result["status"] == "downloaded_not_feature_admitted") is (not truncated)
    if truncated:
        assert result["reason_code"] == "invalid_or_missing_parquet_footer"
