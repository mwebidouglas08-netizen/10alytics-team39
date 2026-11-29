# Member 1 – Data & ML: ICU occupancy

Predicts a region's **ICU occupancy % in the next quarter** from the current quarter's health-system indicators, and stress-tests how many regions would be strained by a repeat of 2020-21.

*Synthetic data: fictional health systems, simulated for this scenario.*

## Files
| File | What it is |
|---|---|
| `ICU_model_colab.ipynb` | Main pipeline: clean, EDA, model, save. Run in Google Colab |
| `icu_pipeline.py` | Same pipeline as a script |
| `ICU_extras_colab.ipynb`, `walkforward_surge.py` | Walk-forward validation and surge stress test |
| `health_performance_clean.csv` | Cleaned, merged data (5,936 rows: 212 regions × 28 quarters) |
| `icu_model.joblib` | Saved Ridge model plus its feature list |
| `metrics.json`, `extras_metrics.json` | Scores and findings |
| `surge_stress_test_by_region.csv` | Stress-test result for each region |
| `*.png` | Charts for the report |

## How to run
**Colab (recommended):** upload a notebook, choose Runtime → Run all, and upload the files it asks for. The main notebook needs the four source CSVs (`country`, `date`, `health_system`, `fact_health_performance`). The extras notebook needs `health_performance_clean.csv`.

**Locally:** create `data/raw/` with the four CSVs, run `pip install pandas numpy scikit-learn matplotlib joblib`, then `python icu_pipeline.py`.

## Use the model
```python
import joblib
bundle = joblib.load("icu_model.joblib")
model, features = bundle["model"], bundle["features"]
pred = model.predict(X[features])   # X needs exactly these 40 columns
```

## Method
- **Target:** ICU occupancy % in the next quarter, per region.
- **Split:** by time, never random. Train on predictors up to 2021 Q3; test from 2021 Q4.
- **Models compared:** persistence baseline (next = current), Ridge, Random Forest, Gradient Boosting.

## Results
**Single split (test from 2021 Q4):**

| Model | MAE (pp) | RMSE (pp) | R² |
|---|---|---|---|
| Persistence | 3.35 | 4.24 | 0.66 |
| Ridge (saved) | 3.11 | 3.89 | 0.71 |
| Random Forest | 3.93 | 5.09 | 0.51 |
| Gradient Boosting | 3.82 | 4.89 | 0.55 |

**Walk-forward validation (18 forecast quarters, 2020 Q3 to 2024 Q4), a fairer test:**

| Model | Mean RMSE (pp) |
|---|---|
| Persistence | 4.49 |
| Random Forest | 4.41 |
| Gradient Boosting | 4.45 |
| Ridge (saved) | 5.37 |

Walk-forward, **Ridge does not reliably beat the baseline** and misses the pandemic surge badly. The tree models are only marginally better than persistence overall. Treat the models as adding little over this quarter's occupancy.

## Surge stress test
Each region's own observed 2020-21 shock is added to its 2024 Q4 occupancy (a scenario, not a forecast; capped at 100%).

| Scenario | Mean ICU | Regions at 85%+ | 90%+ |
|---|---|---|---|
| Today (2024 Q4) | 72.0% | 0 | 0 |
| Repeat of average acute shock | 81.5% | 67 | 14 |
| Repeat of worst quarter | 85.6% | 120 | 57 |

## Key findings
- ICU occupancy averages about 72% before the pandemic and peaks at 84.4% in 2021 Q1.
- The acute phase (2020 Q2 to 2021 Q3) runs 9.5 percentage points above pre-pandemic (2018 Q1 to 2020 Q1).
- Respiratory illness is the strongest correlate of ICU occupancy (r = 0.59).

## Limitations
- The models add little over carrying this quarter's value forward.
- The test period is mostly calm post-pandemic quarters.
- The dataset has no supply or waste columns, and the workforce table was not available.

- | `country_strain_recovery.csv`, `region_strain_recovery.csv`, `country_efficiency.csv`, `spending_wait_los_links.csv` | Strain, recovery, efficiency and link results |
| `analytics_summary.json`, `recommendations_by_band.json` | Ready-made content for the backend analytics endpoints and the frontend alerts screen |
