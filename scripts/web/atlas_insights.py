"""Build the public, rounded Atlas summaries from pinned local evidence only."""

import json
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPORTS = ROOT / "outputs/reports/dataset"


def checked(path, expected):
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Unverified input: {path.name}")
    return path


def historical_observations():
    import pandas as pd

    release = json.loads((ROOT / "configs/monthly_ndmi_release_v1.json").read_bytes())
    folder = ROOT / release["dataset_path"]
    manifest = json.loads(
        checked(folder / "manifest.json", release["dataset_manifest_sha256"]).read_bytes()
    )
    tables = []
    for role, count in release["primary_counts_by_role"].items():
        name = f"{role}.parquet"
        table = pd.read_parquet(
            checked(folder / name, manifest["artifacts"][name]["sha256"]),
            columns=["grid_id", "issue_cutoff_utc", "vegetation_30d_ndmi"],
        )
        if len(table) != count:
            raise ValueError("Unexpected history length")
        tables.append(table)
    history = pd.concat(tables, ignore_index=True)
    dates = pd.to_datetime(history.issue_cutoff_utc, utc=True)
    if (
        history.duplicated(["grid_id", "issue_cutoff_utc"]).any()
        or not dates.dt.year.between(2018, 2023).all()
        or not history.vegetation_30d_ndmi.between(-1, 1).all()
        or history.grid_id.nunique() != 2389
    ):
        raise ValueError("Invalid historical NDMI series")
    return history.assign(month=dates.dt.month, year=dates.dt.year)


def context(history, ids):
    import pandas as pd

    roads = pd.read_parquet(
        checked(
            REPORTS
            / "public_road_context_2022_v1/20261208T231219Z_e43a5da7/cell_road_context.parquet",
            "5117730e96ec1af42fbfa7eeda70144125d7ae296a8751af81124817462c6ffc",
        )
    ).set_index("grid_id", verify_integrity=True)
    contacts = pd.read_csv(
        checked(
            REPORTS
            / "landcover_contacts_v1/20261208T172630Z_abd6264f/candidate_static_contacts.csv",
            "744f0708cc3cfdff1d99f162d120ecacf5a16ce1983eadec22efc96cfdb49001",
        )
    ).set_index("grid_id", verify_integrity=True)
    if (
        set(roads.index) != set(ids)
        or set(contacts.index[contacts.water_scope_included]) != set(ids)
        or not set(history.grid_id).issubset(ids)
    ):
        raise ValueError("Different study areas")
    history_ids = set(history.grid_id)
    seasons = {}
    for season, months in (("summer", [6, 7, 8]), ("winter", [12, 1, 2])):
        groups = history[history.month.isin(months)].groupby("grid_id").vegetation_30d_ndmi
        seasons[season] = groups.agg(["min", "max", "size"]).round(5).to_dict("index")
    results = {}
    for grid in ids:
        road = roads.at[grid, "mapped_highway_density_km_per_km2"]
        edge = contacts.at[grid, "mapped_forest_shrub_urban_edge_km_2017"]
        if not (road >= 0 and edge >= 0 and contacts.at[grid, "native_support_complete"]):
            raise ValueError("Incomplete human contact evidence")
        results[grid] = {
            "roads": round(float(road), 6),
            "edge": round(float(edge), 6),
            "seasons": {key: values.get(grid) for key, values in seasons.items()}
            if grid in history_ids
            else None,
        }
    return results


def explain(history, cells):
    import numpy as np
    import pandas as pd
    import xgboost as xgb

    from wildfire_risk_prediction.atlas_monthly_cells import read_cell

    config = json.loads((ROOT / "configs/atlas_monthly_cells_v1.json").read_bytes())
    selection = json.loads((ROOT / "configs/monthly_ndmi_assistant_selection_v1.json").read_bytes())
    model = xgb.Booster(params={"nthread": 4})
    model.load_model(checked(ROOT / selection["model"], config["model_sha256"]))
    features = selection["features"]
    if (
        model.feature_names != features
        or len(features) != 28
        or selection["output_mode"] != "delta_from_past_30d_ndmi"
        or model.num_boosted_rounds() != selection["tree_count"]
    ):
        raise ValueError("Unexpected model contract")
    results = {}
    for key, spec in config["cells"].items():
        grid = spec["grid_id"]
        example, inputs = read_cell(ROOT, config, key)
        if example != cells[grid]["example"] or set(inputs) != set(features):
            raise ValueError("Stale monthly release")
        matrix = xgb.DMatrix(pd.DataFrame([inputs], columns=features), nthread=4)
        parts = model.predict(matrix, pred_contribs=True)[0].astype(float)
        delta = example["experimental_ndmi"] - example["past_ndmi"]
        if (
            inputs["vegetation_30d_ndmi"] != example["past_ndmi"]
            or abs(float(model.predict(matrix)[0]) - delta) > 1e-7
            or not np.isfinite(parts).all()
            or abs(parts.sum() - delta) > 1e-6
        ):
            raise ValueError("SHAP contributions do not reproduce issued estimate")
        ranked = sorted(zip(features, parts[:-1], strict=True), key=lambda pair: -abs(pair[1]))
        month = pd.Timestamp(example["reference_utc"]).month
        subset = history[
            (history.grid_id == grid) & (history.month == month) & (history.year <= 2021)
        ]
        sample = subset.vegetation_30d_ndmi
        results[grid] = {
            "top": [[name, round(float(value), 9)] for name, value in ranked[:4]],
            "bias": round(float(parts[-1]), 9),
            "rest": round(float(sum(v for _, v in ranked[4:])), 9),
            "years": sorted(map(int, subset.year.unique())),
            "count": len(sample),
            "range": sample.quantile([0, 0.25, 0.5, 0.75, 1]).round(6).tolist()
            if len(sample)
            else [],
        }
    return results


def compile_insights(ids, cells, monthly_hash):
    history = historical_observations()
    return {
        "monthly_sha256": monthly_hash,
        "explanations": explain(history, cells),
        "profiles": context(history, ids),
    }
