"""Read-only, local research presentation service. Never loads or runs a model."""

import json
from collections import Counter
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "outputs/reports/dataset/analytics_delivery_v1/20261208T140328Z_36e3fae7"
EXPECTED = "e7f1b95586313990ba2c023ea439393dda974260b154b0c3a809ee09244c0bfb"
PACKAGE = (
    ROOT / "outputs/reports/dataset/working_research_release_v1/20261207T173736Z_3223ddc8/package"
)
ASSETS = Path(__file__).parent / "web_assets"


class QueryError(ValueError):
    pass


class PresentationStore:
    def __init__(self, folder=DATA, expected=EXPECTED):
        if digest(folder / "readback.json") != expected:
            raise ValueError("Presentation receipt changed")
        self.receipt = expected
        report = json.loads((folder / "readback.json").read_bytes())
        for name, meta in report["artifacts"].items():
            if Path(name).name != name or digest(folder / name) != meta["sha256"]:
                raise ValueError("Presentation artifact changed")
        self.dataset = {
            r["cell_day_id"]: r for r in json.loads((folder / "FactDataset.json").read_bytes())
        }
        self.dim = {
            r["cell_day_id"]: r for r in json.loads((folder / "DimCellDay.json").read_bytes())
        }
        self.scores = json.loads((folder / "FactScore.json").read_bytes())
        self.scenarios = [
            r["scenario_id"] for r in json.loads((folder / "DimScenario.json").read_bytes())
        ]
        self.cohorts = [
            r["cohort_id"] for r in json.loads((folder / "DimCohort.json").read_bytes())
        ]
        self.dictionary = json.loads((folder / "feature_dictionary.json").read_bytes())
        self.scientific_state = json.loads((folder / "scientific_state.json").read_bytes())
        if (
            len(self.dataset) != report["table_rows"]["FactDataset"]
            or len(self.scores) != report["table_rows"]["FactScore"]
        ):
            raise ValueError("Presentation keys changed")
        self.partitions = {(c, s): [] for c in self.cohorts for s in self.scenarios}
        for row in self.scores:
            self.partitions[row["cohort_id"], row["scenario_id"]].append(row)
        self.provinces = sorted({r["province"] for r in self.scores})
        self.dates = sorted({self.dim[r["cell_day_id"]]["date"] for r in self.scores})

    def meta(self):
        return dict(
            dataset_rows=len(self.dataset),
            score_rows=len(self.scores),
            scenarios=self.scenarios,
            cohorts=self.cohorts,
            provinces=self.provinces,
            dates=self.dates,
            dictionary=self.dictionary,
            source_receipt_sha256=self.receipt,
            scientific_state=self.scientific_state,
            mode="stored_historical_results_no_model_execution",
        )

    def rows(self, query):
        if set(query) - {"cohort", "scenario", "province", "date", "grid", "offset", "limit"}:
            raise QueryError("GeÃ§ersiz filtre.")
        cohort, scenario = query.get("cohort"), query.get("scenario")
        if cohort not in self.cohorts or scenario not in self.scenarios:
            raise QueryError("KayÄ±t grubu ve inceleme ayarÄ± seÃ§ilmelidir.")
        province = query.get("province", "")
        if province and province not in self.provinces:
            raise QueryError("GeÃ§ersiz il.")
        stamp = query.get("date", "")
        if stamp:
            try:
                if date.fromisoformat(stamp).isoformat() != stamp:
                    raise ValueError
            except ValueError as exc:
                raise QueryError("Tarih YYYY-AA-GG biÃ§iminde olmalÄ±dÄ±r.") from exc
        try:
            offset, limit = int(query.get("offset", "0")), int(query.get("limit", "50"))
        except ValueError as exc:
            raise QueryError("Sayfa bilgisi geÃ§ersiz.") from exc
        if not (0 <= offset <= 1000000 and 1 <= limit <= 200):
            raise QueryError("Sayfa bÃ¼yÃ¼klÃ¼ÄŸÃ¼ 1â€“200 arasÄ±nda olmalÄ±dÄ±r.")
        rows = [
            r
            for r in self.partitions[cohort, scenario]
            if (not province or r["province"] == province)
            and (not stamp or self.dim[r["cell_day_id"]]["date"] == stamp)
            and (not query.get("grid") or self.dim[r["cell_day_id"]]["grid_id"] == query["grid"])
        ]
        counts = Counter(self.dim[r["cell_day_id"]]["grid_id"] for r in rows)
        return dict(
            total=len(rows),
            score_available=sum(r["score_available"] for r in rows),
            grid_counts=dict(counts),
            offset=offset,
            limit=limit,
            rows=[{**r, **self.dim[r["cell_day_id"]]} for r in rows[offset : offset + limit]],
        )

    def detail(self, key):
        if key not in self.dim:
            raise KeyError(key)
        return dict(
            identity=self.dim[key],
            features=self.dataset.get(key),
            scientific_state=self.scientific_state,
        )


def assets():
    manifest = PACKAGE / "manifest.json"
    if digest(manifest) != "c1f277c7c9f3780d5605aef4e78ad20bb552dfaae85de5eff5b605472f50663c":
        raise ValueError("Geography source manifest changed")
    index = json.loads(manifest.read_bytes())["files"]
    result = {
        "/": (ASSETS / "index.html", "text/html"),
        "/app.js": (ASSETS / "app.js", "text/javascript"),
        "/style.css": (ASSETS / "style.css", "text/css"),
    }
    for name in ("research-map.js", "geography_data.js"):
        key = "historical/interface/" + name
        file = PACKAGE / key
        if digest(file) != index[key]["sha256"]:
            raise ValueError("Geography artifact changed")
        result["/" + name] = (file, "text/javascript")
    return result


def make_handler(store, static=None):
    static = static or {}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def reply(self, status, data, mime="application/json"):
            body = (
                data
                if isinstance(data, bytes)
                else json.dumps(data, ensure_ascii=False, allow_nan=False).encode()
            )
            self.send_response(status)
            self.send_header("Content-Type", mime + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header(
                "Content-Security-Policy",
                (
                    "default-src 'self'; script-src 'self'; style-src 'self'; "
                    "connect-src 'self'; img-src 'self' data:; base-uri 'none'; "
                    "frame-ancestors 'none'"
                ),
            )
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            parsed = urlsplit(self.path)
            try:
                raw = parse_qs(parsed.query, keep_blank_values=True)
                if any(len(v) != 1 for v in raw.values()):
                    raise QueryError("AynÄ± filtre birden fazla verilemez.")
                query = {k: v[0] for k, v in raw.items()}
                if parsed.path in static and not query:
                    file, mime = static[parsed.path]
                    self.reply(200, file.read_bytes(), mime)
                elif parsed.path == "/api/meta" and not query:
                    self.reply(200, store.meta())
                elif parsed.path == "/api/scores":
                    self.reply(200, store.rows(query))
                elif parsed.path == "/api/cell-day" and set(query) == {"key"}:
                    self.reply(200, store.detail(query["key"]))
                else:
                    self.reply(404, {"error": "Sayfa bulunamadÄ±."})
            except QueryError as exc:
                self.reply(400, {"error": str(exc)})
            except KeyError:
                self.reply(404, {"error": "KayÄ±t bulunamadÄ±."})
            except Exception:
                self.reply(500, {"error": "Veri okunamadÄ±."})

    return Handler


def server(store, port=8765, static=None):
    return ThreadingHTTPServer(("127.0.0.1", port), make_handler(store, static))
