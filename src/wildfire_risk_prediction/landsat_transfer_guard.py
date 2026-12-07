"""Fail closed on non-raster and inconsistent range replies; no scientific math changes."""

import hashlib
import json
import multiprocessing
import re

from wildfire_risk_prediction.landsat_local_pilot import (
    BudgetHTTP,
    PilotStop,
    RangeProxy,
    require,
    unsigned,
)

TIFF_MAGIC = (b"II*\x00", b"MM\x00*", b"II+\x00", b"MM\x00+")


def validate_raster_reply(data, headers, *, method, requested_range=None, prior=None):
    """Validate transport identity, not geolocation or scientific acceptance."""
    h = {k.lower(): str(v) for k, v in headers.items()}
    mime = h.get("content-type", "").split(";", 1)[0].strip().lower()
    if mime.startswith("text/") or any(x in mime for x in ("html", "json", "xml")):
        raise PilotStop("raster_nonbinary_content_type")
    encoding = h.get("content-encoding", "identity").lower()
    if encoding not in ("", "identity"):
        raise PilotStop("raster_encoded_reply")
    try:
        length = int(h["content-length"])
    except (ValueError, KeyError):
        raise PilotStop("raster_length_missing_or_invalid") from None
    if length <= 0:
        raise PilotStop("raster_empty_reply")
    if method == "HEAD":
        total = length
    else:
        requested = re.fullmatch(r"bytes=(\d+)-(\d+)", requested_range or "")
        actual = re.fullmatch(r"bytes (\d+)-(\d+)/(\d+)", h.get("content-range", ""))
        if requested is None or actual is None:
            raise PilotStop("raster_range_missing_or_invalid")
        start, end = map(int, requested.groups())
        first, last, total = map(int, actual.groups())
        if not (0 <= start <= end and total > first >= 0 and first <= last < total):
            raise PilotStop("raster_range_invalid_bounds")
        if first != start or last != min(end, total - 1):
            raise PilotStop("raster_range_identity")
        if length != last - first + 1 or len(data) != length:
            raise PilotStop("raster_range_length")
        # Never persist the rejected reply: it can contain a login page or tokens.
        if first == 0 and not data.startswith(TIFF_MAGIC):
            raise PilotStop("raster_tiff_signature_missing")
    identity = {"total": total, "etag": h.get("etag"), "modified": h.get("last-modified")}
    if prior:
        if identity["total"] != prior["total"]:
            raise PilotStop("raster_total_changed")
        for field in ("etag", "modified"):
            if prior.get(field) and identity.get(field) != prior[field]:
                raise PilotStop("raster_object_changed")
    return identity


class GuardedBudgetHTTP(BudgetHTTP):
    """Retain the frozen byte/time limiter, validate before the old proxy caches bytes."""

    def __init__(self, decision, folder):
        super().__init__(decision, folder)
        self.identities = {}
        self.last_stop = None

    def get(self, url, *, role, method="GET", headers=None, maximum=None):
        if self.last_stop:
            raise PilotStop(self.last_stop)
        try:
            data, response_headers = super().get(
                url, role=role, method=method, headers=headers, maximum=maximum
            )
        except PilotStop as exc:
            self.last_stop = str(exc)
            raise
        if role not in ("raster_head", "raster_range"):
            return data, response_headers
        key = hashlib.sha256(unsigned(url).encode()).hexdigest()[:20]
        try:
            if role == "raster_range" and self.ledger[-1]["status"] != 206:
                raise PilotStop("raster_range_status_not_206")
            identity = validate_raster_reply(
                data,
                response_headers,
                method=method,
                requested_range=(headers or {}).get("Range"),
                prior=self.identities.get(key),
            )
            self.identities[key] = identity
        except PilotStop as exc:
            self.last_stop = str(exc)
            (self.folder / "transfer_rejection.json").write_text(
                json.dumps(
                    {
                        "code": self.last_stop,
                        "asset_key": key,
                        "request": self.requests,
                        "received_body_bytes": len(data),
                        "body_sha256": hashlib.sha256(data).hexdigest(),
                        "raw_body_or_credentials_retained": False,
                    },
                    indent=2,
                )
                + "\n",
                encoding="utf-8",
            )
            raise
        return data, response_headers


def _serve_guarded(decision, folder, assets, connection):
    http = GuardedBudgetHTTP(decision, folder)
    proxy = RangeProxy(http)
    try:
        urls = {href: proxy.url(href) for href in assets}
        connection.send({"urls": urls})
        connection.recv()
    except Exception:
        connection.send({"error": "guarded_proxy_process_failed"})
    finally:
        proxy.close()
        (folder / "proxy_close.json").write_text(
            json.dumps({"stop_code": http.last_stop or proxy.last_stop}) + "\n", encoding="utf-8"
        )


class GuardedProcessProxy:
    """Isolated GDAL proxy with sticky rejection and parent-visible safe stop code."""

    def __init__(self, http, assets):
        context = multiprocessing.get_context("spawn")
        parent, child = context.Pipe()
        decision = {
            "original_probe_start_utc": http.start.isoformat(),
            "max_body_bytes": http.limit,
            "max_requests": http.max_requests,
            "max_seconds": http.max_seconds,
            "prior_probe_body_bytes": http.bytes,
            "prior_probe_request_attempts": http.requests,
        }
        self.http, self.connection = http, parent
        self.process = context.Process(
            target=_serve_guarded, args=(decision, http.folder, assets, child), daemon=True
        )
        self.last_stop = None
        self.process.start()
        child.close()
        try:
            require(parent.poll(30), "guarded_proxy_start_timeout")
            result = parent.recv()
            require("urls" in result, "guarded_proxy_start_failed")
            self.urls = result["urls"]
        except Exception:
            self.close()
            raise

    def url(self, href):
        return self.urls[href]

    def close(self):
        try:
            if self.process.is_alive():
                self.connection.send("stop")
                self.process.join(5)
        finally:
            if self.process.is_alive():
                self.process.terminate()
                self.process.join()
            self.connection.close()
            checkpoint = self.http.folder / "network_checkpoint.json"
            if checkpoint.is_file():
                record = json.loads(checkpoint.read_bytes())
                self.http.bytes, self.http.requests = (
                    record["body_bytes"],
                    record["request_attempts"],
                )
            status = self.http.folder / "proxy_close.json"
            if status.is_file():
                self.last_stop = json.loads(status.read_bytes())["stop_code"]
