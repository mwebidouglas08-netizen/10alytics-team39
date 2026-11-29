"""Optional extras for Member 1: (A) walk-forward validation, (B) surge scenario.
Input: health_performance_clean.csv (from icu_pipeline.py). Outputs: reports/figures/*.png, reports/extras_metrics.json"""
import pandas as pd, numpy as np, json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_squared_error, mean_absolute_error

FOOT = "Synthetic data: fictional health systems, simulated for this scenario"
CSV = "data/processed/health_performance_clean.csv"
df = pd.read_csv(CSV).sort_values(["system_id","date_id"]).reset_index(drop=True)

# ---- features (identical to icu_pipeline.py) ----------------------------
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
base = ["icu_occupancy_pct","icu_occupancy_pct_lag1","icu_lag4","icu_roll4","icu_chg1","ed_4hr_pct","ed_4hr_pct_lag1",
  "respiratory_illness_pct","respiratory_illness_pct_lag1","excess_mortality_per_100k","excess_mortality_per_100k_lag1",
  "beds_per_1000","elective_wait_weeks","readmission_30d_pct","avg_length_of_stay_days","health_spend_per_capita_usd",
  "population_thousands","hospitals_count","pop_per_hospital","quarter","is_oecd_member","is_eu_member"]
F = pd.concat([df[base+["date_id","year_quarter","pandemic_phase","target_next_icu","system_id"]]
               .astype({"is_oecd_member":float,"is_eu_member":float}), X_all], axis=1)
features = base + list(X_all.columns)
F = F.dropna(subset=features).reset_index(drop=True)
M = F.dropna(subset=["target_next_icu"]).reset_index(drop=True)
phase_of = df.drop_duplicates("date_id").set_index("date_id")["pandemic_phase"].to_dict()
label_of = df.drop_duplicates("date_id").set_index("date_id")["year_quarter"].to_dict()
rmse = lambda y,p: float(np.sqrt(mean_squared_error(y,p)))

# ---- A. walk-forward validation -----------------------------------------
# Expanding window: for each origin quarter k, train on origins < k, test on origin k (predict k+1).
mk = {"Persistence": None,
      "Ridge": lambda: Ridge(alpha=1.0),
      "RandomForest": lambda: RandomForestRegressor(n_estimators=150, min_samples_leaf=3, random_state=42, n_jobs=-1),
      "GradientBoosting": lambda: GradientBoostingRegressor(random_state=42)}
FIRST = 10   # first test origin (2020 Q2): at least 5 training quarters of history
rows = []
for k in range(FIRST, int(M.date_id.max())+1):
    tr, te = M[M.date_id < k], M[M.date_id == k]
    for name, f in mk.items():
        p = te.icu_occupancy_pct.values if f is None else f().fit(tr[features], tr.target_next_icu).predict(te[features])
        rows.append(dict(origin=k, target_quarter=label_of[k+1], target_phase=phase_of[k+1], model=name,
                         rmse=rmse(te.target_next_icu, p), mae=mean_absolute_error(te.target_next_icu, p), n=len(te)))
W = pd.DataFrame(rows)
summary = W.groupby("model").apply(lambda d: pd.Series({"mean_RMSE": d.rmse.mean(), "mean_MAE": d.mae.mean(),
          "folds_better_than_persistence": None})).round(3)
pers = W[W.model=="Persistence"].set_index("origin").rmse
for m in summary.index:
    summary.loc[m,"folds_better_than_persistence"] = int((W[W.model==m].set_index("origin").rmse < pers).sum()) if m!="Persistence" else None
by_phase = W.pivot_table(index="target_phase", columns="model", values="rmse", aggfunc="mean").round(2)
phase_order = ["Pre-Pandemic","Acute Pandemic","Recovery","Post-Pandemic"]
by_phase = by_phase.reindex([p for p in phase_order if p in by_phase.index])
print(summary); print(by_phase)
print("folds:", W.origin.nunique())

fig, ax = plt.subplots(figsize=(10,4.5))
for m, st in [("Persistence","--"),("Ridge","-"),("RandomForest",":"),("GradientBoosting",":")]:
    d = W[W.model==m]; ax.plot(d.target_quarter, d.rmse, st, marker="o", ms=3, label=m)
ax.set_ylabel("RMSE (pp)"); ax.set_title("Walk-forward validation: one-quarter-ahead error by forecast quarter")
plt.xticks(rotation=60); ax.legend()
fig.text(.01,.01,FOOT,fontsize=7); fig.tight_layout(rect=(0,.03,1,1)); fig.savefig("reports/figures/walkforward_rmse.png",dpi=150); plt.close()

# ---- B. surge stress test (empirical, not a model forecast) ---------------
# The models cannot generate a credible surge: the 2020-21 rise lives in the pandemic-phase flag, not in the
# driver variables (driver coefficients are near zero). So we replay each region's OWN observed shock instead.
last = df[df.date_id == df.date_id.max()].set_index("system_id")
pre_r = df[df.pandemic_phase=="Pre-Pandemic"].groupby("system_id").icu_occupancy_pct.mean()
ac = df[df.pandemic_phase=="Acute Pandemic"].groupby("system_id").icu_occupancy_pct
shock_avg, shock_peak = ac.mean() - pre_r, ac.max() - pre_r
now_r = last.icu_occupancy_pct
scen = {"Today (2024 Q4)": 0*shock_avg,
        "Half-strength repeat (50% of avg acute shock)": 0.5*shock_avg,
        "Repeat of 2020-21 (avg acute shock)": shock_avg,
        "Repeat of 2020-21 peak (worst quarter)": shock_peak}
R = pd.DataFrame({k: (now_r + v).clip(upper=100) for k, v in scen.items()})
meta = last[["system_name","country_name","income_group"]]
tab = pd.DataFrame({"mean_icu_pct": R.mean().round(1), "regions_at_or_above_85": (R>=85).sum(), "regions_at_or_above_90": (R>=90).sum(),
                    "regions_at_or_above_95": (R>=95).sum()})
print("Regions:", len(R)); print(tab)
peak = R.iloc[:, -1].sort_values(ascending=False).head(10)
print(meta.loc[peak.index].assign(projected=peak.round(1)).to_string())
byc = (R.iloc[:, -1] - R.iloc[:, 0]).groupby(meta.country_name).mean().sort_values()
byi = (R.iloc[:, -1] - R.iloc[:, 0]).groupby(meta.income_group).mean().round(1)
print(byi)
R.join(meta).round(2).to_csv("reports/surge_stress_test_by_region.csv")

fig, ax = plt.subplots(figsize=(9,4.5)); x = np.arange(len(tab)); w = .26
for i, (c, lab) in enumerate([("regions_at_or_above_85","85%+"),("regions_at_or_above_90","90%+"),("regions_at_or_above_95","95%+")]):
    ax.bar(x+(i-1)*w, tab[c], w, label=lab)
ax.set_xticks(x); ax.set_xticklabels(["Today\n(2024 Q4)","50% repeat","Repeat 2020-21\n(average)","Repeat 2020-21\n(peak)"], fontsize=8)
ax.set_ylabel("Regions (of 212)"); ax.set_title("ICU stress test: regions above occupancy thresholds"); ax.legend(title="ICU occupancy")
fig.text(.01,.01,FOOT,fontsize=7); fig.tight_layout(rect=(0,.03,1,1)); fig.savefig("reports/figures/surge_stress_test.png",dpi=150); plt.close()

json.dump({"walkforward": {"first_test_origin":"2020 Q2","folds": int(W.origin.nunique()), "summary": summary.to_dict(), "by_target_phase": by_phase.to_dict()},
           "stress_test": {"table": tab.to_dict(), "mean_rise_peak_by_income_group_pp": byi.to_dict(),
                           "largest_country_rise_peak_pp": byc.tail(3).round(1).to_dict(), "smallest_country_rise_peak_pp": byc.head(3).round(1).to_dict()}},
          open("reports/extras_metrics.json","w"), indent=2, default=str)
