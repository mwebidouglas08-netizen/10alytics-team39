# Backend runbook and integration notes

The FastAPI package is at repository root in `app/` (the backend feature branch did not contain a `backend/` directory). Python 3.12+ is requested by `pyproject.toml`.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

Run this API in a separate terminal while developing the frontend. The Vite development server proxies `/api/*` to `http://127.0.0.1:8000` by default, so browser requests use the same origin and also work when testing the Vite page from a phone on the same LAN.

The read-only API reads committed datasets and output artifacts from the repository root. Implemented routes include synthetic observations and comparisons, decision-support prompts, a historical 2025 Q1 prediction snapshot, annual World Bank indicators, and weekly WHO admissions. It does not run live model inference. Rebuild source snapshots with `python scripts/download_world_bank.py` and `python scripts/download_who_weekly.py`. See [API_DOCUMENTATION.md](../API_DOCUMENTATION.md) for the full contracts and limitations. Database, Supabase auth, uploads and model registry from the initial scaffold are not required for these read-only routes.
