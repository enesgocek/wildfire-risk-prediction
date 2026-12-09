"""Consumer planning logic, independent of web UI, training tables and live HTTP.

Evidence must come from an internal, audited adapter, never query/body fields
supplied by a public caller. Flags here do not establish provider provenance.
"""

import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from zoneinfo import ZoneInfo

from shapely import STRtree
from shapely.geometry import Point, shape

from wildfire_risk_prediction.fire_danger_presentation import LABELS, danger_presentation
from wildfire_risk_prediction.forecast_inputs import utc

BANDS = list(LABELS)
HASH = re.compile(r"[a-f0-9]{64}")


def point_key(longitude, latitude):
    for value, limit in ((longitude, 180), (latitude, 90)):
        if type(value) not in (int, float) or not math.isfinite(value) or abs(value) > limit:
            raise ValueError("finite_WGS84_coordinate_required")
    # Matches the existing point-request builder's six-decimal serialization.
    return (f"{longitude:.6f}", f"{latitude:.6f}")


class LocationIndex:
    def __init__(self, features, retained_grid_ids):
        self.ids, self.geometries = [], []
        retained = set(retained_grid_ids)
        seen = set()
        for feature in features:
            grid = feature["properties"]["grid_id"]
            if grid in seen:
                raise ValueError("duplicate_grid_geometry")
            seen.add(grid)
            if grid not in retained:
                continue
            geometry = shape(feature["geometry"])
            if (
                geometry.is_empty
                or not geometry.is_valid
                or geometry.geom_type not in ("Polygon", "MultiPolygon")
            ):
                raise ValueError("valid_grid_polygon_required")
            self.ids.append(grid)
            self.geometries.append(geometry)
        if not retained or set(self.ids) != retained:
            raise ValueError("retained_grid_geometry_missing")
        self.tree = STRtree(self.geometries)

    def resolve(self, longitude, latitude):
        point_key(longitude, latitude)
        point = Point(longitude, latitude)
        grids = sorted(
            self.ids[int(i)]
            for i in self.tree.query(point)
            if self.geometries[int(i)].covers(point)
        )
        return {
            "state": "outside_supported_area"
            if not grids
            else ("supported" if len(grids) == 1 else "multiple_support_cells"),
            "grid_ids": grids,
            "unique_monthly_cell": grids[0] if len(grids) == 1 else None,
        }


@dataclass(frozen=True)
class DayEvidence:
    longitude: float
    latitude: float
    provider_day: str
    fwi: float | None
    retrieved_at_utc: str
    response_sha256: str
    provider_run_utc: str | None = None
    publication_utc: str | None = None
    day_mapping_evidence_sha256: str | None = None
    freshness_evidence_sha256: str | None = None
    freshness_valid_until_utc: str | None = None
    freshness_verified: bool = False
    source_protocol_admitted: bool = False

    def reasons(self, now):
        reasons = []
        if not HASH.fullmatch(self.response_sha256):
            reasons.append("response_identity_missing")
        try:
            retrieved = utc(self.retrieved_at_utc)
            if retrieved > now:
                reasons.append("retrieved_after_request")
        except (ValueError, TypeError, AttributeError):
            reasons.append("invalid_retrieval_time")
            retrieved = None
        if self.source_protocol_admitted is not True:
            reasons.append("source_protocol_not_admitted")
        if self.freshness_verified is not True or not HASH.fullmatch(
            self.freshness_evidence_sha256 or ""
        ):
            reasons.append("freshness_unverified")
        try:
            expiry = utc(self.freshness_valid_until_utc)
            if retrieved is None or expiry <= retrieved or now >= expiry:
                reasons.append("freshness_evidence_expired_or_invalid")
        except (ValueError, TypeError, AttributeError):
            reasons.append("freshness_evidence_expiry_unknown")
        if not HASH.fullmatch(self.day_mapping_evidence_sha256 or ""):
            reasons.append("provider_day_semantics_unverified")
        try:
            run, publication = utc(self.provider_run_utc), utc(self.publication_utc)
            if retrieved is None or not run <= publication <= retrieved <= now:
                reasons.append("source_chronology_invalid")
        except (ValueError, TypeError, AttributeError):
            reasons.append("provider_run_or_publication_unknown")
        return reasons


class ForestPlanner:
    def __init__(self, location_index, evidence, monthly_diagnostic=None):
        self.locations = location_index
        self.evidence = defaultdict(list)
        for record in evidence:
            day = date.fromisoformat(record.provider_day)
            if day.isoformat() != record.provider_day:
                raise ValueError("canonical_provider_day_required")
            key = (*point_key(record.longitude, record.latitude), record.provider_day)
            self.evidence[key].append(record)
        self.monthly = monthly_diagnostic
        # This version is not an admission path for a new monthly production protocol.
        if self.monthly and self.monthly.get("production_admission") is not False:
            raise ValueError("monthly_source_protocol_not_supported_by_this_version")

    def plan(self, longitude, latitude, start_day, day_count, *, now_utc):
        now = utc(now_utc)
        start = date.fromisoformat(start_day)
        if start.isoformat() != start_day:
            raise ValueError("canonical_requested_day_required")
        if start < now.astimezone(ZoneInfo("Europe/Istanbul")).date():
            raise ValueError("consumer_planner_requires_today_or_future_day")
        if type(day_count) is not int or not 1 <= day_count <= 9:
            raise ValueError("request_day_count_must_be_1_to_9_not_a_horizon_guarantee")
        location = self.locations.resolve(longitude, latitude)
        public = {
            "location": {"longitude": longitude, "latitude": latitude},
            "coverage": location["state"],
            "requested_at_utc": now.isoformat(),
            "requested_calendar_timezone": "Europe/Istanbul",
            "daily_label": "Hava kaynaklı yangın tehlikesi",
            "days": [],
            "weekly_fire_probability": None,
            "monthly_context": {
                "state": "not_admitted",
                "message": "Bitki örtüsü tahmini bu konum için henüz doğrulanmadı.",
            },
            "production_admission": False,
        }
        if location["state"] == "outside_supported_area":
            public["message"] = "Bu konum henüz desteklenen çalışma alanında değil."
            public["period_summary"] = {"state": "location_unavailable", "peak_class": None}
            return public
        point = point_key(longitude, latitude)
        for i in range(day_count):
            requested = (start + timedelta(days=i)).isoformat()
            records = self.evidence.get((*point, requested), [])
            record = records[0] if len(records) == 1 else None
            reasons = (
                record.reasons(now)
                if record
                else [
                    "no_exact_point_day_evidence" if not records else "conflicting_source_records"
                ]
            )
            value = record.fwi if record else None
            state = (
                "unavailable" if value is None else ("freshness_unknown" if reasons else "verified")
            )
            display = danger_presentation(value, source_state=state)
            public["days"].append(
                {
                    "requested_day": requested,
                    "state": display["state"],
                    "label": display["display_label"],
                    "danger_class": display["display_band"],
                    "tone": display["display_tone"],
                    "source": {
                        "provider": "EFFIS/GWIS ECMWF",
                        "native_resolution_approx_km": 8,
                        "provider_day": record.provider_day if record else None,
                        "provider_day_matches_requested_local_day_verified": (
                            record is not None
                            and "provider_day_semantics_unverified" not in reasons
                        ),
                        "retrieved_at_utc": record.retrieved_at_utc if record else None,
                        "run_initialization_utc": record.provider_run_utc if record else None,
                        "publication_utc": record.publication_utc if record else None,
                    },
                    "unavailable_reasons": reasons,
                }
            )
        classes = [r["danger_class"] for r in public["days"] if r["danger_class"] is not None]
        complete = len(classes) == day_count
        public["period_summary"] = {
            "state": "all_days_verified" if complete else "incomplete_period",
            "requested_days": day_count,
            "verified_days": len(classes),
            "unknown_days": day_count - len(classes),
            "peak_class": max(classes, key=BANDS.index) if complete else None,
            "verified_class_day_counts": dict(Counter(classes)),
            "message": "Günlük tehlike sınıflarının özeti; yangın çıkma olasılığı değildir."
            if complete
            else "Dönemin tamamını karşılaştırmak için yeterli güncel bilgi yok.",
        }
        if location["state"] == "multiple_support_cells":
            public["monthly_context"]["message"] = "Konum, bitki örtüsü alanlarının sınırında."
        elif self.monthly and location["unique_monthly_cell"] == self.monthly.get("grid_id"):
            public["monthly_context"].update(
                reference_date_utc=self.monthly["reference_cutoff_utc"],
                target_window_start_utc=self.monthly["target_window_start_utc"],
                target_endpoint_utc=self.monthly["target_endpoint_utc"],
                message="Bu bölgedeki aylık bitki örtüsü çalışması henüz deneysel aşamada.",
            )
        return public
