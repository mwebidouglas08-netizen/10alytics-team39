# HealthPulse AI frontend

Responsive React, TypeScript and Vite dashboard for the 10Alytics Global Hackathon 2026. The app reads the committed synthetic analytics outputs for its demo views and checks the live FastAPI root and health routes for backend connectivity.

## Run locally

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Vite prints the local URL (normally `http://localhost:5173`). For a production build, run `npm run build`; preview it with `npm run preview`.

## Configuration

Set `VITE_API_BASE_URL` in `frontend/.env` to the backend origin, without an API path suffix. The default is `http://localhost:8000`.

```env
VITE_API_BASE_URL=http://localhost:8000
```

The backend must allow the Vite origin through CORS. The supplied backend branch currently permits `http://localhost:5173`.

## Backend integration and data contracts

The integrated backend currently exposes:

| Route | Contract | Use |
| --- | --- | --- |
| `GET /` | `{ success, message, data: { service, environment, docs, openapi, health } }` | Service metadata |
| `GET /api/v1/health` | `{ status: "ok" }` | Connection indicator |
| `GET /health` | `{ status: "ok" }` | Health route without API prefix |
| `GET /api/v1/metadata/datasets` | `{ success, message, data: { datasets } }` | Source classification and coverage |
| `GET /api/v1/analytics/country-indicators` | `{ success, message, data: { dataset_id, classification, frequency, source_metadata, coverage, filters, count, items } }` | Annual World Bank country observations |

The backend still has no synthetic-panel analytics or prediction endpoint. The frontend keeps those supplied outputs local and calls only the implemented health and World Bank snapshot routes. `src/api/client.ts` is the typed request boundary.

The **Country indicators** page is a separate real-world mode. It reads the annual WDI snapshot over the API, preserves reported years and missing coverage, and explicitly reports API errors instead of falling back to synthetic values. The six operational dashboard views remain clearly marked synthetic.

### Proposed contracts for Member 2 (not implemented on the backend)

All proposed analytics routes should use the existing common envelope `{ "success": true, "message": "...", "data": { ... } }`. Keep the current health route's raw `{ "status": "ok" }` response as-is.

`GET /api/v1/analytics/observations?country_name=Kenya&start_year=2018&end_year=2024&page=1&page_size=500` should return `{ success, message, data: { items, total, page, page_size } }`. Each item should match the source row fields used by the dashboard: `country_name`, `system_id`, `system_name`, `year`, `quarter`, `year_quarter`, `pandemic_phase`, `icu_occupancy_pct`, `ed_4hr_pct`, `elective_wait_weeks`, `beds_per_1000`, `health_spend_per_capita_usd`, `respiratory_illness_pct`, `excess_mortality_per_100k`, `avg_length_of_stay_days`, `readmission_30d_pct`, and `population_millions`. `country_name` and year bounds should be optional; return empty `items` and `total: 0` for valid filters with no rows.

`GET /api/v1/analytics/country-comparison` should return `{ success, message, data: { definitions, items } }`. Each item should include `country_name`, `who_region`, `income_group`, `strain_score`, `recovery_share`, `recovery_status`, `strain_rank`, `recovery_rank`, `efficiency_residual`, `spend_post`, `beds_post`, and the ICU, ED and elective-wait pre/worst/post values. Include the method definitions and periods with the response so rankings retain their source methodology (strain against the 2018 Q1–2020 Q1 baseline; recovery measured through 2023–24; efficiency residual for 2023–24).

`GET /api/v1/predictions/icu?horizon_quarters=1&country_name=Kenya&system_id=17` should return this proposed shape:

```ts
type MetricSet = {
  test_period_start_quarter: string | null
  mae_pp: number | null
  rmse_pp: number | null
  r2: number | null
}

type ProposedPredictionResponse = {
  success: true
  message: string
  data: {
    model: string
    source_status: { synthetic: boolean; source_label: string; data_as_of_quarter: string | null }
    based_on_quarter: string
    forecast_quarter: string
    horizon_quarters: number
    risk_band_rule: { normal_max_pct: 75; elevated_max_pct: 85 }
    evaluation: {
      holdout: MetricSet | null
      walk_forward: { folds: number | null; mean_mae_pp: number | null; mean_rmse_pp: number | null } | null
      persistence: { mean_mae_pp: number | null; mean_rmse_pp: number | null } | null
    }
    items: Array<{
      system_id: number
      system_name: string
      country_name: string
      based_on_quarter: string
      forecast_quarter: string
      latest_icu_occupancy_pct: number
      predicted_icu_occupancy_pct: number
      risk_band: 'normal' | 'elevated' | 'high'
      confidence_interval: { lower_pct: number; upper_pct: number } | null
    }>
  }
}
```

This is a **proposed contract, not a live endpoint or prediction result**. Use the metric names and period labels shown; make unavailable metric values `null`. Set `source_status` from the data actually served, not a constant. Validate `horizon_quarters` on the server and return a clear 4xx for unsupported horizons. The committed snapshot is based on 2024 Q4 and predicts 2025 Q1; never describe it as a current 2026 forecast.

The demo bundle includes `health_performance_clean.csv` (5,936 quarterly observations for 212 fictional regional systems carrying 32 country labels, 2018 Q1–2024 Q4), the country strain/recovery summary and saved `predictions_next_quarter.json` snapshot. The snapshot forecasts 2025 Q1 from 2024 Q4 with Ridge; it is static historical synthetic data, not a current forecast. No confidence intervals are supplied. The supplied walk-forward summary reports Ridge RMSE (5.368 pp) worse than persistence (4.489 pp). An improved common-fold comparison is available through `python scripts/evaluate_forecasts.py` in the repository root.

Source definitions say the strain score combines ICU occupancy, ED four-hour performance and elective waits relative to the 2018 Q1–2020 Q1 baseline in pre-pandemic standard deviation units. Recovery share is the fraction of peak shock recovered by 2023–24. Efficiency residual compares the 2023–24 outcome score against expected performance from log health spend and beds per 1,000; it is an association, not causality. ICU occupancy is only displayed as reported: staffed capacity and workforce are absent, so the app does not calculate staffed ICU occupancy or workforce availability.

Length of stay is present in the historical observations. The supplied analysis reports spending associations with ED performance and elective waits, but not length of stay; the interface does not imply that spending reduces length of stay.

All sample data is fictional and intended for product demonstration, not clinical or operational decisions. Recommendations shown are the supplied analysis team's non-prescriptive prompts.

## Features

- Global overview with responsive KPIs, quarterly trends, resilience summary and forecast preview.
- Country filter and inclusive start/end year selectors drive historical charts and the observation count.
- System resilience phase analysis with explicit data coverage.
- Capacity indicators and transparent staffing-data limitations.
- Country comparison with strain, recovery and efficiency metrics.
- Regional forecast snapshot, risk bands and supplied model metrics.
- Evidence-linked decision support prompts from the supplied analysis outputs.
- CSV export of the selected historical observations or forecast rows.
- Live backend health status when the configured service is reachable.
- Separate real-world Country indicators page backed by the World Bank snapshot API, with same-year expenditure/resource scatter comparisons and aligned reporting-year controls.
- WHO weekly COVID hospital/ICU admissions are acquired and documented as a separate research dataset; they are not occupancy and are not currently charted or served by an observations route.

## Project layout

```text
src/
  api/          typed FastAPI client
  components/   navigation and shared chart card
  data/         bundled, committed synthetic data sources
  hooks/        backend connection state
  pages/        dashboard sections and layouts
  types/        response and domain interfaces
  utils/        CSV parsing
```

## Current integration limitations

- Synthetic-panel analytics and the historical prediction remain bundled snapshots; only World Bank country indicators are served from the backend.
- Data uses synthetic fictional systems; the dashboard labels it throughout.
- Workforce availability, staffed ICU capacity and confidence intervals are not available in supplied data.
- Only the 2025 Q1 forecast snapshot is present; no horizon selector is shown where no other horizon exists.
