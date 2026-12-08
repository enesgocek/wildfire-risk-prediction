"""Classify transfer failures without logging bodies, private keys or contributor data."""

import hashlib
import json
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, build_opener

import pyarrow.parquet as pq

from wildfire_risk_prediction.ohsome_controls import NoRedirect
from wildfire_risk_prediction.ohsome_error_diagnostics import safe_error_metadata
from wildfire_risk_prediction.road_region_transfer import ENDPOINT


class ResponseCheckError(ValueError):
    """A fixed local reason code; never server-provided text."""


def classified_stream_worker(query, key, destination, cap, queue):
    path = Path(destination)
    partial = path.with_suffix(".partial")
    count = 0
    outcome = {"status": "failed", "phase": "opening_response", "reason_code": None}
    secret = key.encode()
    try:
        request = Request(
            ENDPOINT,
            data=json.dumps(query["body"]).encode(),
            method="POST",
            headers={
                "Authorization": key,
                "Content-Type": "application/json",
                "Accept-Encoding": "identity",
            },
        )
        with build_opener(NoRedirect()).open(request, timeout=270) as response:
            if response.status != 200:
                raise ResponseCheckError("unexpected_http_status")
            declared = response.headers.get("Content-Length")
            if declared is not None:
                try:
                    declared = int(declared)
                except ValueError:
                    raise ResponseCheckError("invalid_content_length") from None
                if declared < 0:
                    raise ResponseCheckError("invalid_content_length")
            outcome["declared_body_bytes"] = declared
            if declared is not None and declared > cap:
                raise ResponseCheckError("declared_file_exceeds_budget")
            if response.headers.get("Content-Encoding", "identity").lower() != "identity":
                raise ResponseCheckError("unsupported_content_encoding")
            outcome["phase"] = "reading_response"
            tail, secret_tail = b"", b""
            with partial.open("xb") as stream:
                while True:
                    block = response.read(min(65536, cap - count + 1))
                    if not block:
                        break
                    count += len(block)
                    if secret in secret_tail + block:
                        raise ResponseCheckError("credential_echo_rejected")
                    if count > cap:
                        raise ResponseCheckError("file_byte_budget_exceeded")
                    if count == len(block):
                        outcome["parquet_header_matches"] = block.startswith(b"PAR1")
                        if not outcome["parquet_header_matches"]:
                            raise ResponseCheckError("invalid_parquet_header")
                    secret_tail = (secret_tail + block)[-len(secret) :]
                    tail = (tail + block)[-4:]
                    stream.write(block)
            outcome["phase"] = "validating_framing"
            outcome["parquet_footer_matches"] = tail == b"PAR1"
            outcome["content_length_matches"] = declared is None or count == declared
            if not outcome["content_length_matches"]:
                raise ResponseCheckError("content_length_mismatch")
            if count < 12 or not outcome["parquet_footer_matches"]:
                raise ResponseCheckError("invalid_or_missing_parquet_footer")
            outcome["phase"] = "validating_parquet_metadata"
            try:
                with pq.ParquetFile(partial) as parquet:
                    metadata = parquet.metadata
                    required = {
                        "geom",
                        "osm_id",
                        "osm_type",
                        "tags",
                        "edit_timestamp",
                        "valid_to_timestamp",
                    }
                    if not required.issubset(parquet.schema_arrow.names):
                        raise ResponseCheckError("required_source_columns_missing")
                    outcome["parquet_rows"] = metadata.num_rows
                    outcome["parquet_row_groups"] = metadata.num_row_groups
            except ResponseCheckError:
                raise
            except Exception:
                raise ResponseCheckError("parquet_metadata_unreadable") from None
            if path.exists():
                raise ResponseCheckError("artifact_already_exists")
            partial.rename(path)
            with path.open("rb") as stream:
                sha = hashlib.file_digest(stream, "sha256").hexdigest()
            outcome.update(status="downloaded_not_feature_admitted", phase="complete", sha256=sha)
    except HTTPError as error:
        outcome.update(
            status="HTTP_" + str(error.code),
            reason_code="http_error",
            safe_http_error=safe_error_metadata(error),
        )
        count += 4097
    except ResponseCheckError as error:
        reason = str(error)  # Only literal codes raised above; never remote content.
        outcome.update(status="response_check_failed", reason_code=reason)
        if (
            reason
            in {"credential_echo_rejected", "invalid_parquet_header", "file_byte_budget_exceeded"}
            and partial.exists()
        ):
            partial.unlink()
    except Exception as error:
        outcome.update(
            status="network_or_local_io_failure",
            reason_code="unexpected_io_exception",
            exception_type=type(error).__name__,
        )
    outcome["body_budget_consumed_upper_bound"] = count
    outcome["quarantined_partial_bytes"] = partial.stat().st_size if partial.exists() else 0
    outcome["partial_is_not_accepted_source"] = partial.exists()
    queue.put(outcome)
