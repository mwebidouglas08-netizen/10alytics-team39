"""Cross-check saved Ridge artifact, historical prediction JSON and holdout metrics."""
from __future__ import annotations

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    df = pd.read_csv(ROOT / "health_performance_clean.csv").sort_values(["system_id", "date_id"]).reset_index(drop=True)
    group = df.groupby("system_id")
    df["target_next_icu"] = group["icu_occupancy_pct"].shift(-1)
    for column in ("icu_occupancy_pct", "ed_4hr_pct", "respiratory_illness_pct", "excess_mortality_per_100k"):
        df[column + "_lag1"] = group[column].shift(1)
    df["icu_lag4"] = group["icu_occupancy_pct"].shift(4)
    df["icu_roll4"] = group["icu_occupancy_pct"].transform(lambda x: x.rolling(4).mean())
    df["icu_chg1"] = df["icu_occupancy_pct"] - df["icu_occupancy_pct_lag1"]
    df["pop_per_hospital"] = df.population_thousands / df.hospitals_count
    cats = ["income_group", "who_region", "area_type", "healthcare_model", "pandemic_phase"]
    dummy = pd.get_dummies(df[cats], drop_first=True).astype(float)
    base = ["icu_occupancy_pct", "icu_occupancy_pct_lag1", "icu_lag4", "icu_roll4", "icu_chg1",
            "ed_4hr_pct", "ed_4hr_pct_lag1", "respiratory_illness_pct", "respiratory_illness_pct_lag1",
            "excess_mortality_per_100k", "excess_mortality_per_100k_lag1", "beds_per_1000",
            "elective_wait_weeks", "readmission_30d_pct", "avg_length_of_stay_days", "health_spend_per_capita_usd",
            "population_thousands", "hospitals_count", "pop_per_hospital", "quarter", "is_oecd_member", "is_eu_member"]
    matrix = pd.concat([df[base + ["is_acute_pandemic", "date_id", "year_quarter", "target_next_icu", "system_id"]]
                        .astype({"is_oecd_member": float, "is_eu_member": float}), dummy], axis=1)
    features = base + list(dummy.columns)
    valid = matrix.dropna().reset_index(drop=True)
    forward_features = pd.concat([df[base].astype({"is_oecd_member": float, "is_eu_member": float}), dummy], axis=1)

    bundle = joblib.load(ROOT / "icu_model.joblib")
    if bundle["model_name"] != "Ridge":
        raise AssertionError(f"Expected saved Ridge artifact, found {bundle['model_name']}")
    if list(bundle["features"]) != features:
        raise AssertionError("Saved model feature names/order differ from reconstructed features")
    model = bundle["model"]
    test = valid[valid.date_id >= 16]
    predicted_test = model.predict(test[features])
    actual_test = test.target_next_icu.to_numpy()
    observed_metrics = {"MAE": round(float(mean_absolute_error(actual_test, predicted_test)), 3),
                        "RMSE": round(float(np.sqrt(mean_squared_error(actual_test, predicted_test))), 3),
                        "R2": round(float(r2_score(actual_test, predicted_test)), 3)}
    expected_metrics = json.loads((ROOT / "metrics.json").read_text(encoding="utf-8"))["results"]["Ridge"]
    if observed_metrics != expected_metrics:
        raise AssertionError(f"Recomputed holdout metrics differ: {observed_metrics} != {expected_metrics}")

    latest_origin = df.date_id.max()
    latest = df[df.date_id == latest_origin].copy()
    latest_matrix = pd.concat([latest[base].astype({"is_oecd_member": float, "is_eu_member": float}),
                               dummy.loc[latest.index]], axis=1)[features]
    predictions = np.clip(model.predict(latest_matrix), 0, 100)
    expected = json.loads((ROOT / "predictions_next_quarter.json").read_text(encoding="utf-8"))
    expected_rows = {int(row["system_id"]): row for row in expected["predictions"]}
    actual_by_id = dict(zip(latest.system_id.astype(int), np.round(predictions, 2)))
    if expected["model"] != bundle["model_name"] or not expected["generated_from"].endswith(latest.year_quarter.iloc[0]):
        raise AssertionError("Historical forecast origin/model metadata does not match the saved artifact")
    if actual_by_id.keys() != expected_rows.keys() or any(abs(float(expected_rows[key]["predicted_icu_occupancy_pct"]) - actual_by_id[key]) > 0.011 for key in actual_by_id):
        raise AssertionError("Historical 2025 Q1 predictions do not match the saved Ridge artifact")
    print(f"PASS: saved {bundle['model_name']} artifact features verified ({len(features)} features)")
    print(f"PASS: holdout metrics match metrics.json for {len(test)} rows: {observed_metrics}")
    print(f"PASS: historical 2025 Q1 forecast matches artifact for {len(actual_by_id)} systems; origin {latest.year_quarter.iloc[0]}")


if __name__ == "__main__":
    main()
