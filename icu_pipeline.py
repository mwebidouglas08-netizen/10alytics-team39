"""Member 1 pipeline: clean -> EDA -> ICU next-quarter forecast -> evaluate -> save."""
import pandas as pd, numpy as np, joblib, json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

FOOT = "Synthetic data: fictional health systems, simulated for this scenario"
R = "data/raw/"
c = pd.read_csv(R+"country.csv"); d = pd.read_csv(R+"date.csv")
s = pd.read_csv(R+"health_system.csv"); f = pd.read_csv(R+"fact_health_performance.csv")

# ---- 4. inspect & clean -------------------------------------------------
assert f.isna().sum().sum() == 0 and not f.duplicated(["system_id","date_id"]).any()
s = s.drop(columns="country_id")   # country_id on the fact always matches; avoid ambiguous second path
df = (f.merge(s, on="system_id").merge(d, on="date_id").merge(c, on="country_id"))
df["quarter_start_date"] = pd.to_datetime(df["quarter_start_date"])
df = df.sort_values(["system_id","date_id"]).reset_index(drop=True)
df.to_csv("data/processed/health_performance_clean.csv", index=False)

# ---- 5. EDA -------------------------------------------------------------
q = df.groupby("date_id").agg(icu=("icu_occupancy_pct","mean"), label=("year_quarter","first"))
fig, ax = plt.subplots(figsize=(10,4)); ax.plot(q.label, q.icu, marker="o")
ax.axvspan("2020 Q2","2021 Q3", alpha=.15, color="red", label="Acute pandemic")
ax.set_xticks(range(0,28,3)); ax.set_xticklabels(q.label[::3], rotation=45)
ax.set_ylabel("Mean ICU occupancy (%)"); ax.set_title("ICU occupancy across all 212 regions"); ax.legend()
fig.text(.01,.01,FOOT,fontsize=7); fig.tight_layout(rect=(0,.03,1,1)); fig.savefig("reports/figures/icu_over_time.png",dpi=150); plt.close()

pre = df[df.pandemic_phase=="Pre-Pandemic"].groupby("country_name").icu_occupancy_pct.mean()
acu = df[df.pandemic_phase=="Acute Pandemic"].groupby("country_name").icu_occupancy_pct.mean()
shock = (acu-pre).sort_values()
fig, ax = plt.subplots(figsize=(8,8)); shock.plot.barh(ax=ax)
ax.set_xlabel("Change in ICU occupancy, acute vs pre-pandemic (pct points)"); ax.set_title("ICU shock by country")
fig.text(.01,.01,FOOT,fontsize=7); fig.tight_layout(rect=(0,.02,1,1)); fig.savefig("reports/figures/icu_shock_by_country.png",dpi=150); plt.close()

num = ["icu_occupancy_pct","beds_per_1000","ed_4hr_pct","elective_wait_weeks","excess_mortality_per_100k",
       "respiratory_illness_pct","readmission_30d_pct","avg_length_of_stay_days","health_spend_per_capita_usd"]
corr = df[num].corr()["icu_occupancy_pct"].drop("icu_occupancy_pct").sort_values()
fig, ax = plt.subplots(figsize=(7,4)); corr.plot.barh(ax=ax); ax.set_title("Correlation with ICU occupancy (all rows)")
fig.text(.01,.01,FOOT,fontsize=7); fig.tight_layout(rect=(0,.03,1,1)); fig.savefig("reports/figures/icu_correlations.png",dpi=150); plt.close()

# ---- 6. model: predict NEXT quarter's ICU occupancy ----------------------
g = df.groupby("system_id")
df["target_next_icu"] = g["icu_occupancy_pct"].shift(-1)
for col in ["icu_occupancy_pct","ed_4hr_pct","respiratory_illness_pct","excess_mortality_per_100k"]:
    df[col+"_lag1"] = g[col].shift(1)
df["icu_lag4"] = g["icu_occupancy_pct"].shift(4)
df["icu_roll4"] = g["icu_occupancy_pct"].transform(lambda x: x.rolling(4).mean())
df["icu_chg1"] = df["icu_occupancy_pct"] - df["icu_occupancy_pct_lag1"]
df["pop_per_hospital"] = df.population_thousands / df.hospitals_count
cats = ["income_group","who_region","area_type","healthcare_model","pandemic_phase"]
X_all = pd.get_dummies(df[cats], drop_first=True).astype(float)
base_feats = ["icu_occupancy_pct","icu_occupancy_pct_lag1","icu_lag4","icu_roll4","icu_chg1",
  "ed_4hr_pct","ed_4hr_pct_lag1","respiratory_illness_pct","respiratory_illness_pct_lag1",
  "excess_mortality_per_100k","excess_mortality_per_100k_lag1","beds_per_1000","elective_wait_weeks",
  "readmission_30d_pct","avg_length_of_stay_days","health_spend_per_capita_usd","population_thousands",
  "hospitals_count","pop_per_hospital","quarter","is_oecd_member","is_eu_member"]
M = pd.concat([df[base_feats+["is_acute_pandemic","date_id","year_quarter","target_next_icu","system_id"]].astype({"is_oecd_member":float,"is_eu_member":float}), X_all], axis=1)
M = M.dropna().reset_index(drop=True)
features = base_feats + list(X_all.columns)

SPLIT = 16   # train: predictor quarters before 2021 Q4 ; test: 2021 Q4 - 2024 Q3 (target 2024 Q4 is last)
train, test = M[M.date_id < SPLIT], M[M.date_id >= SPLIT]
Xtr, ytr, Xte, yte = train[features], train.target_next_icu, test[features], test.target_next_icu

def metrics(y, p): return dict(MAE=round(mean_absolute_error(y,p),3), RMSE=round(float(np.sqrt(mean_squared_error(y,p))),3), R2=round(r2_score(y,p),3))
models = {
  "Persistence (next = current)": None,
  "Ridge": Ridge(alpha=1.0).fit(Xtr, ytr),
  "RandomForest": RandomForestRegressor(n_estimators=300, min_samples_leaf=3, random_state=42, n_jobs=-1).fit(Xtr, ytr),
  "GradientBoosting": GradientBoostingRegressor(random_state=42).fit(Xtr, ytr),
}
res, preds = {}, {}
for n, m in models.items():
    p = test.icu_occupancy_pct.values if m is None else m.predict(Xte)
    preds[n] = p; res[n] = metrics(yte, p)
print(pd.DataFrame(res).T.to_string())

best = min((k for k in res if models[k] is not None), key=lambda k: res[k]["RMSE"])
rf = models["RandomForest"]
imp = pd.Series(rf.feature_importances_, index=features).sort_values().tail(12)
fig, ax = plt.subplots(figsize=(7,5)); imp.plot.barh(ax=ax); ax.set_title("Random Forest: top feature importances")
fig.text(.01,.01,FOOT,fontsize=7); fig.tight_layout(rect=(0,.03,1,1)); fig.savefig("reports/figures/feature_importance.png",dpi=150); plt.close()

t = test.assign(pred=preds[best], actual=yte.values).groupby("date_id").agg(a=("actual","mean"), p=("pred","mean"), l=("year_quarter","first"))
fig, ax = plt.subplots(figsize=(9,4)); ax.plot(t.l, t.a, label="Actual", marker="o"); ax.plot(t.l, t.p, label=f"Predicted ({best})", marker="x")
ax.set_ylabel("Mean next-quarter ICU occupancy (%)"); ax.legend(); plt.xticks(rotation=45)
fig.text(.01,.01,FOOT,fontsize=7); fig.tight_layout(rect=(0,.03,1,1)); fig.savefig("reports/figures/pred_vs_actual.png",dpi=150); plt.close()

# ---- 7. save -------------------------------------------------------------
joblib.dump({"model": models[best], "model_name": best, "features": features,
             "target": "icu_occupancy_pct in the NEXT quarter"}, "models/icu_model.joblib")
json.dump({"results": res, "best": best, "train_rows": len(train), "test_rows": len(test),
           "acute_vs_pre_mean_pp": round(float(df[df.pandemic_phase=='Acute Pandemic'].icu_occupancy_pct.mean()-df[df.pandemic_phase=='Pre-Pandemic'].icu_occupancy_pct.mean()),2),
           "largest_country_shocks": shock.tail(3).round(2).to_dict(), "smallest_country_shocks": shock.head(3).round(2).to_dict(),
           "correlations": corr.round(3).to_dict()}, open("reports/metrics.json","w"), indent=2)
print(json.dumps(json.load(open("reports/metrics.json")), indent=1))
