# ML evaluation

## Existing artifact and snapshot

The supplied model predicts next-quarter synthetic regional ICU occupancy (%). `predictions_next_quarter.json` is based on 2024 Q4 and targets 2025 Q1. It is a historical demonstration snapshot, not a current or future forecast in November 2026. It has no confidence intervals.

The supplied single chronological holdout reports Ridge MAE 3.108 pp, RMSE 3.892 pp, R² 0.712; persistence reports 3.348 pp, 4.244 pp, 0.657. However, the supplied walk-forward summary reports Ridge mean fold RMSE 5.368 pp versus persistence 4.489 pp. The reproducible common-fold run below yields 5.373 pp vs 4.489 pp; Ridge underperforms persistence. Do not claim Ridge is preferred based on the holdout alone.

## Reproducible panel-safe comparison

Run `python scripts/evaluate_forecasts.py` after installing the project dependencies. It evaluates 18 common target quarters (2020 Q3–2024 Q4), retaining system identities and chronological expanding origins. Numeric scaling, imputation and categorical encoding are fit inside each training fold. Persistence, seasonal-naive, four-quarter moving average, Ridge and Random Forest are evaluated against the same regional observations. Results are written to `reports/walkforward_evaluation.json` and `reports/walkforward_fold_metrics.csv`.

Run `python scripts/validate_ridge_snapshot.py` to reconstruct the supplied model features, verify the serialized Ridge model, recalculate its single-holdout metrics, and compare all historical 2025 Q1 regional values to the saved forecast JSON. This validation uses the checked-in cleaned CSV; the original generation CSVs are absent, so the original raw-data cleaning pipeline itself cannot be reproduced from this repository.

| Model | Mean fold MAE (pp) | Mean fold RMSE (pp) | Pooled OOF MAE (pp) | Pooled OOF RMSE (pp) | Pooled R² |
| --- | ---: | ---: | ---: | ---: | ---: |
| Persistence | 3.609 | 4.489 | 3.609 | **4.559** | **0.661** |
| Seasonal naive | 6.327 | 7.477 | 6.327 | 8.004 | -0.044 |
| 4-quarter moving average | 3.714 | 4.526 | 3.714 | 4.656 | 0.647 |
| Ridge | 4.475 | 5.373 | 4.475 | 6.641 | 0.281 |
| Random Forest | **3.588** | **4.414** | **3.588** | 4.593 | 0.656 |

The fold-mean RMSE gives Random Forest a small lead, while pooled out-of-fold RMSE and R² favor persistence; Random Forest has a marginally lower pooled MAE. On the pooled RMSE primary criterion, persistence is retained as the conservative benchmark. This is no evidence of a robust generalizable ML gain. Ridge is not selected. No new current forecast is generated. The committed 2025 Q1 Ridge snapshot remains unchanged and historical.

Model outputs remain exploratory because the panel is synthetic, not externally validated, covers one-quarter horizons only, and has no staffed ICU capacity denominator. Forecast output should be identified as occupancy only as the synthetic source labels it; never translate it into admissions or bed occupancy estimates.
