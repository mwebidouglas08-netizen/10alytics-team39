# HealthPulse AI Backend

Production-oriented FastAPI backend for the HealthPulse AI healthcare analytics and resource optimisation platform.

## Status

Initial implementation scaffold created in this workspace. The system targets:
- FastAPI REST API (`/api/v1`)
- Supabase PostgreSQL via SQLAlchemy 2.0
- Supabase Auth JWT verification
- Healthcare monitoring, analytics, workforce, alerts, recommendations, datasets, ML integration
- Docker, tests, OpenAPI docs, deployment docs

## Quick Start (Local)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

## Documentation

- `docs/API_REFERENCE.md`
- `docs/FRONTEND_INTEGRATION.md`
- `docs/ML_INTEGRATION.md`
- `docs/DEPLOYMENT.md`
- Swagger UI: `/docs`
- OpenAPI JSON: `/openapi.json`

## Important Notes

- Uses Supabase PostgreSQL as target database; no SQLite fallback for final system.
- No secrets committed. Configure `.env` from `.env.example`.
- Synthetic/demo data must be explicitly labeled and seeded only intentionally in development.
- Missing ML models return explicit model-unavailable errors; no fake predictions.
