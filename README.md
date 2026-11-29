# Member 1 – Data & ML: ICU occupancy forecast

Predicts a region's **ICU occupancy % in the next quarter** from the current quarter's health-system indicators.

*Synthetic data: fictional health systems, simulated for this scenario.*

## Files
| File | What it is |
|---|---|
| `ICU_model_colab.ipynb` | Full pipeline as a notebook (clean, EDA, model, save). Easiest to run in Google Colab |
| `icu_pipeline.py` | Same pipeline as a script |
| `health_performance_clean.csv` | Cleaned, merged dataset (5,936 rows: 212 regions × 28 quarters) |
| `icu_model.joblib` | Saved model plus its feature list |
| `metrics.json` | Model scores and EDA figures |
| `icu_over_time.png`, `icu_shock_by_country.png`, `icu_correlations.png`, `feature_importance.png`, `pred_vs_actual.png` | Charts for the report |

## How to run
**Colab (recommended):** upload the notebook, choose Runtime → Run all, and upload the four source CSVs (`country`, `date`, `health_system`, `fact_health_performance`) when asked.

**Locally:** create `data/raw/` with the four CSVs, then run `pip install pandas numpy scikit-learn matplotlib joblib` and `python icu_pipeline.py`. The script writes to `data/processed/`, `models/` and `reports/`.

## Use the model
```python
import joblib
bundle = joblib.load("icu_model.joblib")
model, features = bundle["model"], bundle["features"]
# X must contain exactly these columns, in this order
pred = model.predict(X[features])
```
Inputs include current and lagged ICU occupancy, ED 4-hour %, respiratory illness %, excess mortality, bed capacity, spend, and region attributes.

## Method
- **Target:** ICU occupancy % in the next quarter, per region.
- **Split:** by time, not randomly. Train on predictors up to 2021 Q3; test from 2021 Q4 onward.
- **Models compared:** persistence baseline, Ridge, Random Forest, Gradient Boosting.

## Results (test set)
| Model | MAE (pp) | RMSE (pp) | R² |
|---|---|---|---|
| Persistence (next = current) | 3.35 | 4.24 | 0.66 |
| **Ridge (saved)** | **3.11** | **3.89** | **0.71** |
| Random Forest | 3.93 | 5.09 | 0.51 |
| Gradient Boosting | 3.82 | 4.89 | 0.55 |

## Key findings
- ICU occupancy averages about 72% before the pandemic and peaks at 84.4% in 2021 Q1.
- Acute pandemic phase (2020 Q2 to 2021 Q3) runs 9.5 percentage points above pre-pandemic (2018 Q1 to 2020 Q1), across all 212 regions.
- Respiratory illness is the strongest correlate of ICU occupancy (r = 0.59).

## Limitations
- Ridge only modestly beats the persistence baseline.
- Tree models can't predict beyond the range seen in training, so they did worse here.
- The test period is mostly the calm post-pandemic stretch, so it says little about how well the model would handle a new surge.
- The dataset has no supply or waste columns, and the workforce table was not available.
