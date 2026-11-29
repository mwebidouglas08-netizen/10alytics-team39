"""Panel-safe expanding-origin model comparison for the fictional quarterly dataset."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "health_performance_clean.csv"
OUT = ROOT / "reports"
FIRST_ORIGIN = 10  # 2020 Q2 origin; predict 2020 Q3 onward through 2024 Q4


def rmse(y, pred):
    return float(np.sqrt(mean_squared_error(y, pred)))


def main():
    df = pd.read_csv(DATA).sort_values(["system_id", "date_id"]).reset_index(drop=True)
    group = df.groupby("system_id", sort=False)
    df["target_next_icu"] = group["icu_occupancy_pct"].shift(-1)
    for col in ("icu_occupancy_pct", "ed_4hr_pct", "respiratory_illness_pct", "excess_mortality_per_100k"):
        df[f"{col}_lag1"] = group[col].shift(1)
    df["icu_lag4"] = group["icu_occupancy_pct"].shift(4)
    df["icu_roll4"] = group["icu_occupancy_pct"].transform(lambda values: values.rolling(4).mean())
    df["icu_change1"] = df["icu_occupancy_pct"] - df["icu_occupancy_pct_lag1"]
    df["pop_per_hospital"] = df["population_thousands"] / df["hospitals_count"].replace(0, np.nan)

    numeric = ["icu_occupancy_pct", "icu_occupancy_pct_lag1", "icu_lag4", "icu_roll4", "icu_change1",
               "ed_4hr_pct", "ed_4hr_pct_lag1", "respiratory_illness_pct", "respiratory_illness_pct_lag1",
               "excess_mortality_per_100k", "excess_mortality_per_100k_lag1", "beds_per_1000",
               "elective_wait_weeks", "readmission_30d_pct", "avg_length_of_stay_days",
               "health_spend_per_capita_usd", "population_thousands", "hospitals_count", "pop_per_hospital",
               "quarter", "is_oecd_member", "is_eu_member"]
    categorical = ["income_group", "who_region", "area_type", "healthcare_model", "pandemic_phase"]
    quarters = df.drop_duplicates("date_id").set_index("date_id")["year_quarter"].to_dict()
    df = df.dropna(subset=numeric + ["target_next_icu"]).reset_index(drop=True)

    preprocessor = ColumnTransformer([
        ("numeric", Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())]), numeric),
        ("category", Pipeline([("impute", SimpleImputer(strategy="most_frequent")),
                               ("encode", OneHotEncoder(handle_unknown="ignore"))]), categorical),
    ])
    models = {
        "Ridge": Pipeline([("prepare", preprocessor), ("model", Ridge(alpha=1.0))]),
        "RandomForest": Pipeline([("prepare", preprocessor), ("model", RandomForestRegressor(
            n_estimators=80, min_samples_leaf=3, random_state=42, n_jobs=-1))]),
    }
    folds = []
    out_of_fold_actual: dict[str, list[float]] = {}
    out_of_fold_pred: dict[str, list[float]] = {}
    for origin in range(FIRST_ORIGIN, int(df.date_id.max()) + 1):
        train = df[(df.date_id < origin) & df.target_next_icu.notna()]
        test = df[df.date_id == origin]
        if train.empty or test.empty:
            continue
        y = test["target_next_icu"].to_numpy()
        observed = test["icu_occupancy_pct"].to_numpy()
        seasonal = test["icu_lag4"].to_numpy()
        moving_average = test["icu_roll4"].to_numpy()
        predictions = {"Persistence": observed, "SeasonalNaive": seasonal, "MovingAverage4": moving_average}
        for name, estimator in models.items():
            estimator.fit(train[numeric + categorical], train.target_next_icu)
            predictions[name] = estimator.predict(test[numeric + categorical])
        for name, pred in predictions.items():
            out_of_fold_actual.setdefault(name, []).extend(y.tolist())
            out_of_fold_pred.setdefault(name, []).extend(np.asarray(pred).tolist())
            folds.append({"origin_quarter": quarters.get(origin), "target_quarter": quarters.get(origin + 1),
                          "model": name, "n_systems": len(test), "mae_pp": float(mean_absolute_error(y, pred)),
                          "rmse_pp": rmse(y, pred), "r2": float(r2_score(y, pred))})

    result = pd.DataFrame(folds)
    if result.empty:
        raise RuntimeError("No walk-forward folds were produced")
    summary = result.groupby("model").agg(folds=("target_quarter", "nunique"), mean_fold_mae_pp=("mae_pp", "mean"),
                                           mean_fold_rmse_pp=("rmse_pp", "mean"), mean_fold_r2=("r2", "mean")).reset_index()
    persistence_rmse = result[result.model == "Persistence"].set_index("target_quarter").rmse_pp
    better = {}
    for model in result.model.unique():
        this = result[result.model == model].set_index("target_quarter").rmse_pp
        better[model] = int((this < persistence_rmse).sum())
    summary["folds_beating_persistence"] = summary.model.map(better)
    OUT.mkdir(exist_ok=True)
    result.to_csv(OUT / "walkforward_fold_metrics.csv", index=False)
    payload = {"dataset": "synthetic fictional regional systems", "target": "next-quarter ICU occupancy (%)",
               "error_unit": "percentage points", "evaluation": "expanding chronological origins; same 18 target quarters and same systems for all models",
               "origin_start": result.origin_quarter.min(), "target_start": result.target_quarter.min(),
               "target_end": result.target_quarter.max(), "folds": int(result.target_quarter.nunique()),
               "model_summary": summary.set_index("model").round(4).to_dict(orient="index"),
               "pooled_out_of_fold_metrics": {name: {"mae_pp": float(mean_absolute_error(out_of_fold_actual[name], out_of_fold_pred[name])),
                   "rmse_pp": rmse(out_of_fold_actual[name], out_of_fold_pred[name]),
                   "r2": float(r2_score(out_of_fold_actual[name], out_of_fold_pred[name]))} for name in out_of_fold_actual},
               "fold_metrics_file": "reports/walkforward_fold_metrics.csv",
               "limitations": ["Synthetic data", "No independent real-world validation", "No staffing denominator", "Forecast horizon is one quarter"]}
    (OUT / "walkforward_evaluation.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(summary.round(3).to_string(index=False))
    print(f"Saved {payload['folds']} common folds: {payload['target_start']} to {payload['target_end']}")


if __name__ == "__main__":
    main()
