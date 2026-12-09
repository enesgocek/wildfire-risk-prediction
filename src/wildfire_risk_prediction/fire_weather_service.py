"""Parse official WMS point indices; missing output is never low danger."""

import math
from datetime import date
from html.parser import HTMLParser

LABELS = {
    "Fire Weather Index (FWI)": "fwi",
    "Initial Spread Index (ISI)": "isi",
    "Build Up Index (BUI)": "bui",
    "Fine Fuel Moisture Code (FFMC)": "ffmc",
    "Duff Moisture Code (DMC)": "dmc",
    "Drought Code (DC)": "dc",
    "Anomaly Index": "anomaly",
    "Ranking Index": "ranking",
}


class IndexTable(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows, self.row, self.cell = [], None, None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.row = []
        elif tag == "td" and self.row is not None:
            self.cell = []

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag == "td" and self.cell is not None:
            self.row.append(" ".join("".join(self.cell).split()))
            self.cell = None
        elif tag == "tr" and self.row is not None:
            self.rows.append(self.row)
            self.row = None


def parse_indices(html):
    parser = IndexTable()
    parser.feed(html)
    result = {}
    for row in parser.rows:
        if len(row) != 2 or row[0] not in LABELS:
            continue
        name = LABELS[row[0]]
        if name in result:
            raise ValueError("duplicate_index_field")
        try:
            value = float(row[1])
        except ValueError as exc:
            raise ValueError("missing_or_placeholder_index") from exc
        if not math.isfinite(value) or (name != "anomaly" and value < 0):
            raise ValueError("invalid_numeric_index")
        if name == "ranking" and value > 100:
            raise ValueError("ranking_outside_percentile_bounds")
        result[name] = value
    if set(result) != set(LABELS.values()):
        raise ValueError("incomplete_index_response")
    return result


def point_parameters(longitude, latitude, valid_day):
    if not math.isfinite(longitude) or not math.isfinite(latitude):
        raise ValueError("finite_coordinates_required")
    if not -179.9 <= longitude <= 179.9 or not -89.9 <= latitude <= 89.9:
        raise ValueError("coordinate_bounds")
    date.fromisoformat(valid_day)
    # WMS 1.1.1 EPSG:4326: longitude,latitude; centre pixel is the supplied point.
    return {
        "SERVICE": "WMS",
        "VERSION": "1.1.1",
        "REQUEST": "GetFeatureInfo",
        "LAYERS": "ecmwf.query",
        "QUERY_LAYERS": "ecmwf.query",
        "STYLES": "",
        "SRS": "EPSG:4326",
        "BBOX": ",".join(
            f"{value:.6f}"
            for value in (longitude - 0.1, latitude - 0.1, longitude + 0.1, latitude + 0.1)
        ),
        "WIDTH": 101,
        "HEIGHT": 101,
        "X": 50,
        "Y": 50,
        "INFO_FORMAT": "text/html",
        "FORMAT": "image/png",
        "FEATURE_COUNT": 1,
        "TIME": valid_day,
    }
