# HealthPulse AI

HealthPulse AI is a healthcare analytics and decision-support demonstration for the 10Alytics Global Hackathon 2026. It combines a React dashboard, a FastAPI service scaffold, and an explicitly synthetic quarterly demonstration dataset. It is not a clinical system.

## Project status

- The frontend contains six synthetic operational views plus a separate real-world Country Indicators view.
- The FastAPI application exposes service metadata, health checks, dataset metadata and the World Bank country-indicator endpoint. Synthetic-panel analytics and prediction routes are not implemented.
- The regional operational dataset is synthetic: 5,936 quarterly observations for 212 fictional systems carrying 32 country labels from 2018 Q1 through 2024 Q4.
- The saved Q1 2025 prediction output is a historical demonstration snapshot, not a current forecast.
- Real-world country indicators are a separate annual data mode; synthetic regional values are never represented as country observations.

## Run locally

Backend (Python 3.12+):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

Frontend (Node.js 20+):

```powershell
cd frontend
npm ci
Copy-Item .env.example .env
npm run dev
```

Rebuild versioned real-data snapshots and rerun the walk-forward comparison from the repository root:

```powershell
.\.venv\Scripts\Activate.ps1
python scripts/download_world_bank.py
python scripts/download_who_weekly.py
python scripts/evaluate_forecasts.py
python scripts/validate_ridge_snapshot.py
python -m pytest -q
```

Set `VITE_API_BASE_URL` in `frontend/.env` when the API is not at `http://localhost:8000`.

## Documentation

- [Frontend guide](frontend/README.md)
- [Architecture and integration status](ARCHITECTURE.md)
- [API contract and implemented endpoints](API_DOCUMENTATION.md)
- [Data sources](DATA_SOURCES.md)
- [Data methodology and limitations](DATA_METHODOLOGY.md)
- [ML evaluation](ML_EVALUATION.md)
- [Project brief](PROJECT_BRIEF.md)

## Safety and interpretation

The dashboard supports exploratory operational analysis only. Synthetic operational values are not observed health-system facts. National World Bank indicators are annual and country-level, so they cannot be joined to fictional quarterly regions or used as ICU occupancy inputs. Correlations do not establish causality. ICU staffing denominators, reliable workforce availability, and a model-backed current forecast are not available in this repository.
