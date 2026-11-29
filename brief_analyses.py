"""Member 1: analyses named in the challenge brief that do not need the workforce table.
Input: data/processed/health_performance_clean.csv.  Outputs: reports/brief/*.csv, reports/figures/brief_*.png, reports/brief/brief_findings.json"""
import pandas as pd, numpy as np, json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

FOOT = "Synthetic data: fictional health systems, simulated for this scenario"
df = pd.read_csv("data/processed/health_performance_clean.csv")
EU = sorted(df[df.is_eu_member == 1].country_name.unique())          # the 10 EU members in the dataset (UK is not one)
NORDIC_DE = ["Sweden", "Norway", "Denmark", "Finland", "Germany"]
out = {}
def save(fig, name):
    fig.text(.01, .01, FOOT, fontsize=7); fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(f"reports/figures/brief_{name}.png", dpi=150); plt.close(fig)

cy = lambda col: df.groupby(["country_name", "year"])[col].mean().unstack()          # country x year means
cq = lambda col: df.groupby(["country_name", "date_id"])[col].mean().unstack()       # country x quarter means
qlabel = df.drop_duplicates("date_id").set_index("date_id").year_quarter

# ---- 1. elective waits 2019 vs 2021, by country -------------------------------
W = cy("elective_wait_weeks"); t1 = pd.DataFrame({"wait_2019": W[2019], "wait_2021": W[2021]}); t1["change_weeks"] = t1.wait_2021 - t1.wait_2019
t1["change_pct"] = 100 * t1.change_weeks / t1.wait_2019; t1 = t1.sort_values("change_weeks", ascending=False)
med = t1.change_weeks.median(); similar = (t1.change_weeks - med).abs() <= 2
t1["within_2wk_of_median"] = similar; t1.round(2).to_csv("reports/brief/elective_wait_2019_vs_2021.csv")
print("overall mean wait 2019/2021 (all regions):", round(df[df.year == 2019].elective_wait_weeks.mean(), 2), round(df[df.year == 2021].elective_wait_weeks.mean(), 2))
print("country change: median", round(med, 2), "min", t1.change_weeks.min().round(2), "max", t1.change_weeks.max().round(2), "| within 2 wk of median:", int(similar.sum()), "of", len(t1))
print("outliers:", t1[~similar].change_weeks.round(1).to_dict())
out["elective_2019_vs_2021"] = {"all_regions_mean_2019": round(df[df.year == 2019].elective_wait_weeks.mean(), 2), "all_regions_mean_2021": round(df[df.year == 2021].elective_wait_weeks.mean(), 2),
    "median_country_change_weeks": round(med, 2), "countries_within_2wk_of_median": int(similar.sum()), "of": len(t1), "outliers_weeks": t1[~similar].change_weeks.round(1).to_dict(),
    "largest": t1.change_weeks.head(3).round(1).to_dict(), "smallest": t1.change_weeks.tail(3).round(1).to_dict()}
fig, ax = plt.subplots(figsize=(8, 9)); s = t1.sort_values("change_weeks")
ax.barh(s.index, s.change_weeks, color=np.where(s.within_2wk_of_median, "tab:blue", "tab:orange")); ax.axvline(med, color="k", ls="--", lw=.8)
ax.set_xlabel(f"Change in median elective wait, 2019 to 2021 (weeks); dashed = median ({med:.1f}); orange = more than 2 weeks from median"); ax.set_title("Elective waits: 2021 vs 2019 by country")
ax.xaxis.label.set_size(8); save(fig, "elective_2019_vs_2021")

# ---- 2. Nordics + Germany after 2021, quarter by quarter ----------------------
Q = cq("elective_wait_weeks"); post = [d for d in Q.columns if qlabel[d] >= "2021 Q4"]
t2 = Q.loc[NORDIC_DE, post].T; t2.index = [qlabel[d] for d in post]; base19 = W.loc[NORDIC_DE, 2019]
t2.round(2).to_csv("reports/brief/nordics_germany_waits_after_2021.csv")
rows = []
for c in NORDIC_DE:
    s = Q.loc[c]; peak_d = s.idxmax(); back = [d for d in post if s[d] <= base19[c] * 1.10]
    rows.append({"country": c, "wait_2019": round(base19[c], 2), "peak_wait": round(s.max(), 2), "peak_quarter": qlabel[peak_d], "wait_2021Q4": round(s[post[0]], 2),
                 "wait_2024Q4": round(s[post[-1]], 2), "first_quarter_within_10pct_of_2019": qlabel[back[0]] if back else "never"})
t2s = pd.DataFrame(rows); print(t2s.to_string()); t2s.to_csv("reports/brief/nordics_germany_summary.csv", index=False); out["nordics_germany"] = t2s.to_dict(orient="records")
fig, ax = plt.subplots(figsize=(10, 5))
for c in NORDIC_DE:
    ax.plot(t2.index, t2[c], marker="o", ms=3, label=c); ax.axhline(base19[c], color=ax.lines[-1].get_color(), ls=":", lw=.7)
ax.set_ylabel("Median elective wait (weeks)"); ax.set_title("Elective waits after 2021 (dotted = each country's 2019 level)"); plt.xticks(rotation=60); ax.legend(ncol=5, fontsize=8); save(fig, "nordics_germany_waits")

# ---- 3 & 4. UK vs EU: elective waits and spending ----------------------------
S = cy("health_spend_per_capita_usd")
def uk_eu(M, name):
    eu = M.loc[EU].mean(); uk = M.loc["United Kingdom"]
    t = pd.DataFrame({"UK": uk, "EU_mean": eu, "UK_minus_EU": uk - eu, "UK_over_EU_pct": 100 * (uk / eu - 1)}); t.index.name = "year"; return t
t3, t4 = uk_eu(W, "wait"), uk_eu(S, "spend")
t3["UK_vs_own_2019_pct"] = 100 * (t3.UK / t3.UK[2019] - 1); t3["EU_vs_own_2019_pct"] = 100 * (t3.EU_mean / t3.EU_mean[2019] - 1)
t3.round(2).to_csv("reports/brief/uk_vs_eu_elective_wait.csv"); t4.round(1).to_csv("reports/brief/uk_vs_eu_spending.csv")
print(t3.round(1).to_string()); print(t4.round(0).to_string())
avg_uk, avg_eu = S.loc["United Kingdom"].mean(), S.loc[EU].mean().mean(); print("spend avg 2018-24 UK / EU:", round(avg_uk), round(avg_eu), round(100 * (avg_uk / avg_eu - 1), 1), "%")
eu_countries_rank = S.mean(axis=1).loc[EU + ["United Kingdom"]].sort_values(ascending=False); print(eu_countries_rank.round(0).to_dict())
out["uk_vs_eu"] = {"eu_members": EU, "wait": t3.round(2).reset_index().to_dict(orient="records"), "spend": t4.round(1).reset_index().to_dict(orient="records"),
                   "avg_spend_uk": round(avg_uk), "avg_spend_eu": round(avg_eu), "uk_spend_rank_among_11": int(list(eu_countries_rank.index).index("United Kingdom")) + 1}
fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
for ax, t, lab in [(axes[0], t3, "Median elective wait (weeks)"), (axes[1], t4, "Health spend per person (USD)")]:
    ax.plot(t.index, t.UK, marker="o", label="United Kingdom"); ax.plot(t.index, t.EU_mean, marker="s", label="EU members (average of 10)"); ax.set_ylabel(lab); ax.legend(fontsize=8); ax.set_xticks(t.index)
axes[0].set_title("Elective waits"); axes[1].set_title("Health spending"); save(fig, "uk_vs_eu")

# ---- 5. ED 4-hour performance and respiratory illness -------------------------
qm = df.groupby("date_id")[["ed_4hr_pct", "respiratory_illness_pct"]].mean(); qm.index = [qlabel[d] for d in qm.index]
pre_mask = [l <= "2020 Q1" for l in qm.index]
ed_pre, ed_min_q = qm.ed_4hr_pct[pre_mask].mean(), qm.ed_4hr_pct.idxmin(); drop_q = qm.ed_4hr_pct.diff().idxmin()
resp_pre, resp_peak_q = qm.respiratory_illness_pct[pre_mask].mean(), qm.respiratory_illness_pct.idxmax()
after = qm.respiratory_illness_pct.loc[resp_peak_q:]; back_q = after[after <= resp_pre * 1.05]
print("ED pre", round(ed_pre, 1), "lowest", ed_min_q, round(qm.ed_4hr_pct.min(), 1), "| biggest one-quarter fall into", drop_q, round(qm.ed_4hr_pct.diff().min(), 1))
print("Resp pre", round(resp_pre, 2), "peak", resp_peak_q, round(qm.respiratory_illness_pct.max(), 2), "| back within 5% of pre:", back_q.index[0] if len(back_q) else "never")
print(qm.round(1).T.to_string())
qm.round(2).to_csv("reports/brief/ed_and_respiratory_by_quarter.csv")
rp = df.groupby("pandemic_phase").respiratory_illness_pct.mean().round(2).reindex(["Pre-Pandemic", "Acute Pandemic", "Recovery", "Post-Pandemic"]); print(rp.to_dict())
out["ed_respiratory"] = {"ed_pre_mean": round(ed_pre, 1), "ed_lowest_quarter": ed_min_q, "ed_lowest_value": round(qm.ed_4hr_pct.min(), 1), "biggest_one_quarter_fall_into": drop_q, "biggest_fall_pp": round(qm.ed_4hr_pct.diff().min(), 1),
    "resp_pre_mean": round(resp_pre, 2), "resp_peak_quarter": resp_peak_q, "resp_peak_value": round(qm.respiratory_illness_pct.max(), 2), "resp_back_within_5pct_of_pre": back_q.index[0] if len(back_q) else "never", "resp_by_phase": rp.to_dict()}
fig, axes = plt.subplots(2, 1, figsize=(10, 7), sharex=True)
for ax, c, lab, p in [(axes[0], "ed_4hr_pct", "ED 4-hour performance (%)", ed_pre), (axes[1], "respiratory_illness_pct", "Respiratory illness consultations (% of population)", resp_pre)]:
    ax.plot(qm.index, qm[c], marker="o", ms=3); ax.axhline(p, color="gray", ls="--", lw=.8); ax.set_ylabel(lab); ax.axvspan("2020 Q2", "2021 Q3", alpha=.12, color="red")
axes[0].set_title("ED performance and respiratory illness (all 212 regions; dashed = pre-pandemic mean; shaded = acute phase)"); axes[1].set_xticks(range(0, 28, 3)); axes[1].set_xticklabels(qm.index[::3], rotation=45); save(fig, "ed_respiratory")

# ---- 6. long-running disease trends -------------------------------------------
meta = df.drop_duplicates("country_name").set_index("country_name")[["who_region", "income_group"]]
def trend_table(col, by):
    t = cy(col).join(meta[by]).groupby(by).mean(); return t
res = {}
fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))
for ax, col, lab in [(axes[0], "cardiovascular_prevalence_pct", "Cardiovascular disease (% of population)"), (axes[1], "diabetes_prevalence_pct", "Diabetes (% of adults 20-79, age-adjusted)")]:
    t = trend_table(col, "who_region"); t.round(3).to_csv(f"reports/brief/{col}_by_who_region.csv")
    slope = t.apply(lambda r: np.polyfit(t.columns.astype(float), r.values, 1)[0], axis=1)
    res[col] = {r: {"2018": round(t.loc[r, 2018], 2), "2024": round(t.loc[r, 2024], 2), "change_pp": round(t.loc[r, 2024] - t.loc[r, 2018], 2), "slope_pp_per_year": round(slope[r], 3)} for r in t.index}
    print(col); print(pd.DataFrame(res[col]).T.to_string())
    for r in t.index: ax.plot(t.columns, t.loc[r], marker="o", ms=3, label=r.replace(" Region", ""))
    ax.set_ylabel(lab, fontsize=8); ax.set_title(lab.split("(")[0].strip() + " by WHO region"); ax.legend(fontsize=6, loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=3, frameon=False)
ci = trend_table("cancer_incidence_per_100k", "income_group").loc[["High income", "Upper middle income", "Lower middle income", "Low income"]]; ci.round(2).to_csv("reports/brief/cancer_incidence_by_income_group.csv")
print(ci.round(1).to_string()); print("ratio high/low:", (ci.loc["High income"] / ci.loc["Low income"]).round(2).to_dict())
res["cancer"] = {g: {"2018": round(ci.loc[g, 2018], 1), "2020": round(ci.loc[g, 2020], 1), "2024": round(ci.loc[g, 2024], 1), "change_2018_2024_pct": round(100 * (ci.loc[g, 2024] / ci.loc[g, 2018] - 1), 1)} for g in ci.index}
for g in ["High income", "Low income"]: axes[2].plot(ci.columns, ci.loc[g], marker="o", label=g)
axes[2].set_ylabel("New cancer diagnoses per 100,000 (recorded)"); axes[2].set_title("Recorded cancer incidence: high vs low income"); axes[2].legend(fontsize=8)
for ax in axes: ax.set_xticks(range(2018, 2025))
save(fig, "disease_trends"); out["disease_trends"] = res
json.dump(out, open("reports/brief/brief_findings.json", "w"), indent=1, default=str)
