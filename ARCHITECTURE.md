# Architecture and integration status

```text
frontend/ (React 18 + TypeScript + Vite)
  ├─ six synthetic operational analytics views (bundled, clearly labelled data)
  └─ Country indicators + aligned-year resources view ── GET /api/v1/analytics/country-indicators
                                   └─ data/processed World Bank CSV snapshot
FastAPI app (app/main.py)
  ├─ GET /, /health, /api/v1/health
  ├─ GET /api/v1/metadata/datasets
  └─ GET /api/v1/analytics/country-indicators
ML scripts + saved synthetic artifact (root scripts and model files)
```

The backend branch was a service scaffold; analytics and prediction routes were not present. Integration adds an endpoint for the acquired World Bank snapshot and dataset metadata. The WHO weekly snapshot is acquired and described in metadata, but it is not currently exposed as chart data. The frontend retains its existing synthetic analytics and historical forecast files; it does not call a nonexistent prediction API or silently fall back when its real-data request fails.

The existing frontend health client uses `VITE_API_BASE_URL`. CORS origins are configured with backend `CORS_ORIGINS`. The API reads a local, reproducible CSV snapshot and does not require a database. The existing Supabase and SQLAlchemy backend scaffold is not needed for this read-only data route.

## Git integration

The integration work is on local branch `integration/healthpulse-final`. It is based on the frontend branch, with the backend scaffold merged as an unrelated history and root-file conflicts reconciled. The ML artifacts and scripts were already present in the frontend branch ancestry from `main`; no separate remote ML branch was found. Original branches and main are preserved. This integration branch has not been pushed.
