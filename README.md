# HealthPulse AI

HealthPulse AI is a healthcare analytics and decision-support demonstration for the 10Alytics Global Hackathon 2026. It combines a React dashboard, a FastAPI service scaffold, and an explicitly synthetic quarterly demonstration dataset. It is not a clinical system.

## Project status

- The frontend contains six synthetic operational views plus separate World Bank country-indicator and WHO weekly admissions views.
- FastAPI serves the committed synthetic panel and summary artifacts, historical prediction/evaluation outputs, World Bank country indicators and WHO admissions observations.
- The regional operational dataset is synthetic: 5,936 quarterly observations for 212 fictional systems carrying 32 country labels from 2018 Q1 through 2024 Q4.
- The saved Q1 2025 prediction output is a historical demonstration snapshot, not a current forecast.
- Real-world country indicators are a separate annual data mode; synthetic regional values are never represented as country observations.

## Run locally

Start the backend and frontend in separate terminals. The frontend dev server proxies API calls to the local backend; when testing on a phone, use the computer's LAN IP and keep both devices on the same network.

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

Leave `VITE_API_BASE_URL` blank for local Vite proxying and same-origin production hosting. For a separately hosted frontend, set it to a backend origin reachable from the browser; configure the backend's `CORS_ORIGINS` to allow the frontend origin.

## Documentation

- [Frontend guide](frontend/README.md)
- [Architecture and integration status](ARCHITECTURE.md)
- [API contract and implemented endpoints](API_DOCUMENTATION.md)
- [Data sources](DATA_SOURCES.md)
- [Data methodology and limitations](DATA_METHODOLOGY.md)
- [ML evaluation](ML_EVALUATION.md)
- [Project brief](PROJECT_BRIEF.md)

## Safety and interpretation

The dashboard supports exploratory operational analysis only. Synthetic operational values are not observed health-system facts. National World Bank indicators are annual and country-level, while WHO COVID admissions are weekly counts; neither is joined to fictional quarterly regions or used as ICU occupancy input. Correlations do not establish causality. ICU staffing denominators, reliable workforce availability and a model-backed current forecast are not available in this repository. The API's prediction route serves only the historical 2025 Q1 demonstration snapshot.
