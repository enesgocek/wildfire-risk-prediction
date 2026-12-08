"""Framing checks for a fixed public OSM archive, independent of model labels."""

import json
import struct
import zlib
from datetime import UTC, datetime
from pathlib import Path

URL = "https://download.geofabrik.de/europe/turkey/turkey-180101.osm.pbf"
SIZE = 212_164_905
ETAG = '"ca56129-561c01e44e540"'
CHUNK = 4 * 1024**2


def _varint(raw, offset):
    value = 0
    for shift in range(0, 70, 7):
        if offset >= len(raw):
            raise ValueError("Truncated protobuf integer")
        byte = raw[offset]
        offset += 1
        value |= (byte & 127) << shift
        if not byte & 128:
            return value, offset
    raise ValueError("Oversized protobuf integer")


def fields(raw):
    result, offset = {}, 0
    while offset < len(raw):
        key, offset = _varint(raw, offset)
        field, wire = key >> 3, key & 7
        if not field:
            raise ValueError("Invalid protobuf field")
        if wire == 0:
            value, offset = _varint(raw, offset)
        elif wire == 2:
            size, offset = _varint(raw, offset)
            if offset + size > len(raw):
                raise ValueError("Truncated protobuf field")
            value = raw[offset : offset + size]
            offset += size
        elif wire in {1, 5}:
            size = 8 if wire == 1 else 4
            if offset + size > len(raw):
                raise ValueError("Truncated fixed protobuf field")
            value = raw[offset : offset + size]
            offset += size
        else:
            raise ValueError("Unsupported protobuf wire type")
        result.setdefault(field, []).append(value)
    return result


def pbf_header(prefix):
    if len(prefix) < 4:
        raise ValueError("Missing PBF prefix")
    header_size = struct.unpack(">I", prefix[:4])[0]
    if not 0 < header_size <= 65536:
        raise ValueError("Invalid PBF block header size")
    head = fields(prefix[4 : 4 + header_size])
    if head.get(1) != [b"OSMHeader"]:
        raise ValueError("Expected OSMHeader block")
    size = head[3][0]
    blob = prefix[4 + header_size : 4 + header_size + size]
    if len(blob) != size:
        raise ValueError("Truncated OSMHeader blob")
    encoded = fields(blob)
    if 1 in encoded:
        raw = encoded[1][0]
    elif 3 in encoded:
        decoder = zlib.decompressobj()
        raw = decoder.decompress(encoded[3][0], 65537)
        if len(raw) > 65536 or not decoder.eof or decoder.unused_data:
            raise ValueError("Invalid compressed OSMHeader")
    else:
        raise ValueError("Unsupported OSMHeader compression")
    header = fields(raw)
    timestamp = header.get(32, [None])[0]
    return {
        "replication_timestamp_unix": timestamp,
        "replication_timestamp_utc": datetime.fromtimestamp(timestamp, UTC).isoformat()
        if timestamp is not None
        else None,
        "header_block_bytes": 4 + header_size + size,
        "required_features": [v.decode("ascii") for v in header.get(4, [])],
    }


def validate_range(response, start, end, total=SIZE, etag=ETAG):
    if response.status != 206:
        raise ValueError("Exact partial-content response required")
    if response.headers.get("Content-Range") != f"bytes {start}-{end}/{total}":
        raise ValueError("Unexpected range response")
    if int(response.headers.get("Content-Length", "-1")) != end - start + 1:
        raise ValueError("Range content length mismatch")
    if response.headers.get("ETag") != etag:
        raise ValueError("Archive identity changed")
    if response.headers.get("Content-Encoding", "identity").lower() != "identity":
        raise ValueError("Unexpected archive transport encoding")


def validate_pbf_framing(path):
    count, header_count, size = 0, 0, Path(path).stat().st_size
    with Path(path).open("rb") as stream:
        while prefix := stream.read(4):
            if len(prefix) != 4:
                raise ValueError("Truncated PBF block prefix")
            header_size = struct.unpack(">I", prefix)[0]
            if not 0 < header_size <= 65536:
                raise ValueError("Invalid PBF block header")
            header = stream.read(header_size)
            if len(header) != header_size:
                raise ValueError("Truncated PBF block header")
            values = fields(header)
            kind, blob_size = values[1][0], values[3][0]
            if kind not in {b"OSMHeader", b"OSMData"} or not 0 < blob_size <= 32 * 1024**2:
                raise ValueError("Unexpected PBF block type or size")
            if count == 0 and kind != b"OSMHeader":
                raise ValueError("First block is not OSMHeader")
            header_count += kind == b"OSMHeader"
            if stream.tell() + blob_size > size:
                raise ValueError("Truncated PBF data blob")
            stream.seek(blob_size, 1)
            count += 1
    if header_count != 1 or count < 2:
        raise ValueError("Incomplete PBF archive")
    return {
        "pbf_blocks": count,
        "header_blocks": header_count,
        "all_compressed_payloads_decoded": False,
    }


def write_json(path, value):
    path = Path(path)
    temporary = path.with_name(path.name + ".pending")
    temporary.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)
