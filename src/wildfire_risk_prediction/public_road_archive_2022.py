"""Second fixed archive; reuse the frozen PBF/range protocol with explicit identity."""

from wildfire_risk_prediction.public_road_archive import (
    pbf_header as pbf_header,
)
from wildfire_risk_prediction.public_road_archive import (
    validate_pbf_framing as validate_pbf_framing,
)
from wildfire_risk_prediction.public_road_archive import (
    validate_range as _validate_range,
)
from wildfire_risk_prediction.public_road_archive import (
    write_json as write_json,
)

URL = "https://download.geofabrik.de/europe/turkey/turkey-220101.osm.pbf"
SIZE = 391_645_041
ETAG = '"17580771-5d491b904cfc0"'
CHUNK = 8 * 1024**2


def validate_range(response, start, end):
    return _validate_range(response, start, end, total=SIZE, etag=ETAG)


def prior_received_bytes(states):
    if len(states) != 4 or states[-1]["status"] != "archive_received_not_feature_acceptance":
        raise ValueError("Previous acquisition sources incomplete")
    old = sum(
        sum(r["body_budget_consumed_upper_bound"] for r in state["attempts"])
        for state in states[:3]
    )
    archive = sum(r["reserved_body_bytes"] for r in states[3]["requests"])
    if old != 43_944_029 or archive != 212_164_956:
        raise ValueError("Prior conservative budget changed")
    return old + archive
