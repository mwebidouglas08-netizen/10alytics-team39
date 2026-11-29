"""Member 1: (1) waiting-time trend analysis, (2) prediction exports for the backend.
Needs: health_performance_clean.csv and icu_model.joblib (from icu_pipeline.py)."""
import pandas as pd, numpy as np, joblib, json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

FOOT = "Synthetic data: fictional health systems, simulated for this scenario"
df = pd.read_csv("data/processed/health_performance_clean.csv").sort_values(["system_id","date_id"]).reset_index(drop=True)

# ---------- 1. waiting-time trends ----------
q = df.groupby("date_id").agg(label=("year_quarter","first"), wait=("elective_wait_weeks","mean"),
                              ed=("ed_4hr_pct","mean"), icu=("icu_occupancy_pct","mean"))
ph = df.groupby("pandemic_phase")[["elective_wait_weeks","ed_4hr_pct","icu_occupancy_pct"]].mean().round(2)
ph = ph.reindex(["Pre-Pandemic","Acute Pandemic","Recovery","Post-Pandemic"])
print(ph)
print("peak wait quarter:", q.wait.idxmax(), q.label[q.wait.idxmax()], round(q.wait.max(),2), "| lowest ED quarter:", q.label[q.ed.idxmin()], round(q.ed.min(),1))
pre = df[df.pandemic_phase=="Pre-Pandemic"].groupby("country_name")[["elective_wait_weeks","ed_4hr_pct"]].mean()
acu = df[df.pandemic_phase=="Acute Pandemic"].groupby("country_name")[["elective_wait_weeks","ed_4hr_pct"]].mean()
chg = (acu - pre).round(2)
print("wait change top:", chg.elective_wait_weeks.sort_values().tail(3).to_dict(), "bottom:", chg.elective_wait_weeks.sort_values().head(3).to_dict())
print("ED change worst:", chg.ed_4hr_pct.sort_values().head(3).to_dict())
lastq = q.iloc[-1]; print("latest quarter:", lastq.label, round(lastq.wait,2), round(lastq.ed,1))

fig, axes = plt.subplots(2, 1, figsize=(10, 7), sharex=True)
for ax, col, lab in [(axes[0], "wait", "Mean elective wait (weeks)"), (axes[1], "ed", "Mean ED 4-hour performance (%)")]:
    ax.plot(q.label, q[col], marker="o", ms=3); ax.set_ylabel(lab)
    ax.axvspan("2020 Q2","2021 Q3", alpha=.15, color="red", label="Acute pandemic")
axes[0].legend(); axes[0].set_title("Waiting-time trends across all 212 regions")
axes[1].set_xticks(range(0,28,3)); axes[1].set_xticklabels(q.label[::3], rotation=45)
fig.text(.01,.01,FOOT,fontsize=7); fig.tight_layout(rect=(0,.03,1,1)); fig.savefig("reports/figures/waiting_time_trends.png", dpi=150); plt.close()

# ---------- 2. prediction exports ----------
bundle = joblib.load("models/icu_model.joblib"); model, features = bundle["model"], bundle["features"]
src = open("walkforward_surge.py").read()
g = {}
exec(src.split("# ---- A. walk-forward")[0], g)
F, M, phase_of, label_of = g["F"], g["M"], g["phase_of"], g["label_of"]
assert list(features) == list(g["features"]), "feature list mismatch"

# (a) out-of-sample test-set predictions (predictors from 2021 Q4 onward, as in the main evaluation)
test = M[M.date_id >= 16].copy()
test["predicted_icu_next_qtr"] = np.clip(model.predict(test[features]), 0, 100)
test["persistence_baseline"] = test.icu_occupancy_pct
meta = df.drop_duplicates("system_id").set_index("system_id")[["system_name","country_name"]]
tout = test.join(meta, on="system_id")
tout["forecast_quarter"] = (tout.date_id + 1).map(label_of)
tout = tout.rename(columns={"target_next_icu":"actual_icu_next_qtr"})[
    ["system_id","system_name","country_name","forecast_quarter","actual_icu_next_qtr","predicted_icu_next_qtr","persistence_baseline"]].round(2)
tout.to_csv("reports/predictions_test_set.csv", index=False)
y, p, b = tout.actual_icu_next_qtr, tout.predicted_icu_next_qtr, tout.persistence_baseline
rep = {n: {"MAE": round(mean_absolute_error(y,x),3), "RMSE": round(float(np.sqrt(mean_squared_error(y,x))),3), "R2": round(r2_score(y,x),3)} for n,x in [("model",p),("persistence",b)]}
print("test-set check:", rep, len(tout), "rows")

# (b) forward forecast: next quarter (2025 Q1) for every region, from 2024 Q4 data
origin = F[F.date_id == F.date_id.max()].sort_values("system_id").copy()
origin["predicted_icu_occupancy_pct"] = np.clip(model.predict(origin[features]), 0, 100)
fc = origin.join(meta, on="system_id")
fc["forecast_quarter"] = "2025 Q1"; fc["based_on_quarter"] = label_of[int(origin.date_id.iloc[0])]
fc["latest_icu_occupancy_pct"] = fc.icu_occupancy_pct
fc["model"] = bundle["model_name"]
fc["risk_band"] = pd.cut(fc.predicted_icu_occupancy_pct, [-1, 75, 85, 101], labels=["normal","elevated","high"])
out = fc[["system_id","system_name","country_name","based_on_quarter","forecast_quarter","latest_icu_occupancy_pct",
          "predicted_icu_occupancy_pct","risk_band","model"]].round(2)
out.to_csv("reports/predictions_next_quarter.csv", index=False)
json.dump({"generated_from": "health_performance_clean.csv, quarter 2024 Q4", "model": bundle["model_name"],
           "note": "Synthetic data. Model only slightly beats persistence; use as a rough planning aid.",
           "risk_band_rule": "normal <=75, elevated 75-85, high >85 (predicted ICU occupancy %)",
           "predictions": out.astype({"risk_band":str}).to_dict(orient="records")},
          open("reports/predictions_next_quarter.json","w"), indent=1)
print(out.risk_band.value_counts().to_dict(), "| mean predicted", round(out.predicted_icu_occupancy_pct.mean(),1), "| mean latest", round(out.latest_icu_occupancy_pct.mean(),1))
print(out.head(3).to_string())
json.dump({"waiting_time_by_phase": ph.to_dict(), "test_set_check": rep}, open("reports/waiting_and_export_metrics.json","w"), indent=1, default=str)
