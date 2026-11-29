# HealthPulse AI frontend

Responsive React, TypeScript and Vite dashboard for the 10Alytics Global Hackathon 2026. Synthetic analytics, historical prediction artifacts and real-world country indicators are served through the FastAPI API; no synthetic data files are bundled in the frontend build.

## Run locally

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Start the backend in a second terminal from the repository root before opening the dashboard (commands below). Vite prints the frontend URL (normally `http://localhost:5173`). Both the development server and local production preview proxy `/api/*` to FastAPI. For phone testing on the same network, open the Vite machine's LAN IP; API requests are proxied back to FastAPI on the developer machine. For a production build, run `npm run build`; preview it with `npm run preview`.

## Configuration

For local development, leave `VITE_API_BASE_URL` blank. Vite proxies `/api/*` to `VITE_API_PROXY_TARGET`, which defaults to `http://127.0.0.1:8000`. This avoids browser CORS and device-localhost problems. For a separately hosted frontend, set `VITE_API_BASE_URL` to a backend origin reachable from the user's browser, without an API path suffix; the backend must allow that frontend origin through CORS. For same-origin production hosting behind a reverse proxy, keep it blank and route `/api/*` to FastAPI.

```env
VITE_API_BASE_URL=
VITE_API_PROXY_TARGET=http://127.0.0.1:8000
```

Start FastAPI from the repository root:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Backend integration and data contracts

The integrated backend exposes:

| Route | Contract | Use |
| --- | --- | --- |
| `GET /` | `{ success, message, data: { service, environment, docs, openapi, health } }` | Service metadata |
| `GET /api/v1/health` | `{ status: "ok" }` | Connection indicator |
| `GET /health` | `{ status: "ok" }` | Health route without API prefix |
| `GET /api/v1/metadata/datasets` | `{ success, message, data: { datasets } }` | Source classification and coverage |
| `GET /api/v1/analytics/country-indicators` | `{ success, message, data: { dataset_id, classification, frequency, source_metadata, coverage, filters, count, items } }` | Annual World Bank country observations |
| `GET /api/v1/analytics/observations` | Filtered/paginated synthetic quarterly rows with source and coverage metadata | Global, resilience and capacity views |
| `GET /api/v1/analytics/country-comparison` | Existing country summary definitions and values | Country comparison and overview |
| `GET /api/v1/analytics/decision-support` | Committed risk-band prompt wording | Evidence-led decision support |
| `GET /api/v1/predictions/icu` | Historical 2025 Q1 forecast and evaluation artifacts | Synthetic historical prediction view |
| `GET /api/v1/analytics/who-admissions/countries` | Countries present in WHO snapshot | WHO admissions selector |
| `GET /api/v1/analytics/who-admissions` | Country-filtered weekly reported admissions, retaining null weeks | WHO admissions view |

`src/api/client.ts` is the typed request boundary. The frontend has no bundled operational CSV or synthetic forecast/summary JSON; these versioned files remain in the repository and FastAPI reads them as the source of truth. The prediction endpoint serves the historical 2024 Q4 → 2025 Q1 artifact only. It does not run a live model or produce a current forecast.

The **Country indicators** page is a separate real-world mode. It reads the annual WDI snapshot over the API and preserves reporting gaps. **WHO admissions** is another separate real-world page with a country filter, weekly date range, admissions measure selector, gap-aware chart and CSV export. Admission counts are not occupancy and do not feed the synthetic prediction.

The demo bundle includes `health_performance_clean.csv` (5,936 quarterly observations for 212 fictional regional systems carrying 32 country labels, 2018 Q1–2024 Q4), the country strain/recovery summary and saved `predictions_next_quarter.json` snapshot. The snapshot forecasts 2025 Q1 from 2024 Q4 with Ridge; it is static historical synthetic data, not a current forecast. No confidence intervals are supplied. The supplied walk-forward summary reports Ridge RMSE (5.368 pp) worse than persistence (4.489 pp). An improved common-fold comparison is available through `python scripts/evaluate_forecasts.py` in the repository root.

Source definitions say the strain score combines ICU occupancy, ED four-hour performance and elective waits relative to the 2018 Q1–2020 Q1 baseline in pre-pandemic standard deviation units. Recovery share is the fraction of peak shock recovered by 2023–24. Efficiency residual compares the 2023–24 outcome score against expected performance from log health spend and beds per 1,000; it is an association, not causality. ICU occupancy is only displayed as reported: staffed capacity and workforce are absent, so the app does not calculate staffed ICU occupancy or workforce availability.

Length of stay is present in the historical observations. The supplied analysis reports spending associations with ED performance and elective waits, but not length of stay; the interface does not imply that spending reduces length of stay.

All sample data is fictional and intended for product demonstration, not clinical or operational decisions. Recommendations shown are the supplied analysis team's non-prescriptive prompts.

## Features

- Global overview with responsive KPIs, quarterly trends, resilience summary and forecast preview.
- Country filter and inclusive start/end year selectors drive historical charts and dynamically reported country/system coverage.
- System resilience phase analysis with explicit data coverage.
- Capacity indicators and transparent staffing-data limitations.
- Country comparison with strain, recovery and efficiency metrics.
- Country comparison CSV export of the displayed summary rows.
- Historical prediction snapshot, risk bands and supplied holdout/walk-forward metrics.
- Evidence-linked decision support prompts from the supplied analysis outputs.
- CSV export of selected historical observations, forecast rows, country comparison and WHO admissions.
- Live backend health status, independently retryable analytics requests and connection-specific startup guidance. Real-world WHO and World Bank views remain accessible if synthetic scenario endpoints are unavailable.
- Separate real-world Country indicators page backed by the World Bank snapshot API, with same-year expenditure/resource scatter comparisons and aligned reporting-year controls.
- WHO weekly COVID hospital/ICU admissions are charted by country as admissions, with null reporting weeks retained as gaps.
- Desktop navigation can be collapsed and reopened; mobile navigation uses a slide-in drawer. Chart, table and filter layouts reflow for narrow screens.
- Evidence-led visual design separates synthetic scenarios from real-world sources, highlights source limitations and supports keyboard-visible focus.

## Project layout

```text
src/
  api/          typed FastAPI client
  components/   navigation and shared chart card
  hooks/        backend connection state
  pages/        dashboard sections and layouts
  types/        response and domain interfaces
  utils/        shared utilities
```

## Current integration limitations

- API service routes read committed snapshots; the backend does not train or load a model for live inference.
- Original synthetic generation input tables were not found in the reachable repository branches. The committed cleaned panel is the supported source of synthetic dashboard observations.
- Data uses synthetic fictional systems; the dashboard labels it throughout.
- Workforce availability, staffed ICU capacity and confidence intervals are not available in supplied data.
- Only the 2025 Q1 forecast snapshot is present; no horizon selector is shown where no other horizon exists.
- WHO admission reporting is uneven and null weekly observations are retained as gaps. Admissions are not occupancy or staffed capacity.
