# Member 1 - Data & ML (ICU occupancy)
Run: `pip install pandas numpy scikit-learn matplotlib joblib` then `python icu_pipeline.py` (raw CSVs in data/raw/).
Outputs: data/processed/health_performance_clean.csv, models/icu_model.joblib, reports/figures/*.png, reports/metrics.json
Load model: `b = joblib.load("models/icu_model.joblib"); b["model"], b["features"]`
Target: a region's ICU occupancy % in the NEXT quarter. Split by time (train predictors before 2021 Q4, test after).
