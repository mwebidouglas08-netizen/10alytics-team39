# Architecture and integration status

```text
frontend/ (React 18 + TypeScript + Vite)
  ├─ synthetic overview/resilience/capacity/comparison/prediction/decision views
  │    ├─ GET /api/v1/analytics/observations
  │    ├─ GET /api/v1/analytics/country-comparison
  │    ├─ GET /api/v1/analytics/decision-support
  │    └─ GET /api/v1/predictions/icu (historical snapshot only)
  ├─ Country indicators ── GET /api/v1/analytics/country-indicators
  │    └─ data/processed World Bank CSV snapshot
  └─ WHO admissions ── GET /api/v1/analytics/who-admissions
       └─ data/processed/who_covid_weekly_admissions.csv
FastAPI app (app/main.py)
  ├─ GET /, /health, /api/v1/health
  ├─ GET /api/v1/metadata/datasets
  ├─ GET /api/v1/analytics/*
  └─ GET /api/v1/predictions/icu
ML scripts + saved synthetic artifact (root scripts and model files)
```

FastAPI serves the versioned synthetic panel, precomputed country summaries, non-prescriptive prompts, historical prediction/evaluation artifacts, the annual World Bank snapshot and the weekly WHO admissions snapshot. The frontend contains no duplicate synthetic CSV or forecast/summary JSON. WHO admissions remain a separate real-world data mode and do not feed the synthetic occupancy forecast.

The existing frontend health client uses `VITE_API_BASE_URL`. CORS origins are configured with backend `CORS_ORIGINS`. The API reads a local, reproducible CSV snapshot and does not require a database. The existing Supabase and SQLAlchemy backend scaffold is not needed for this read-only data route.

## Git integration

The integration work is on local branch `integration/healthpulse-final`. It is based on the frontend branch, with the backend scaffold merged as an unrelated history and root-file conflicts reconciled. The ML artifacts and scripts were already present in the frontend branch ancestry from `main`; no separate remote ML branch was found. Original branches and main are preserved. This integration branch has not been pushed.
