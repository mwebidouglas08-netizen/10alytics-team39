# Backend runbook

The FastAPI package is at repository root in `app/` (the backend feature branch did not contain a `backend/` directory). Python 3.12+ is requested by `pyproject.toml`.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

The data API reads the committed World Bank snapshot. Rebuild it with `python scripts/download_world_bank.py`. See [API_DOCUMENTATION.md](../API_DOCUMENTATION.md) for routes and limitations. Analytics routes for the synthetic panel and an inference endpoint are not yet implemented. Database, Supabase auth, uploads, and model registry in the initial scaffold are not wired into the implemented read-only analytics routes.
