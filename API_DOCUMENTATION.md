# API documentation

The FastAPI local default is `http://127.0.0.1:8000`. In local frontend development, Vite proxies same-origin `/api/*` requests to that address (`VITE_API_PROXY_TARGET` can override it). For a separately hosted frontend, set `VITE_API_BASE_URL` to a browser-reachable API origin and configure backend `CORS_ORIGINS` accordingly.

## Implemented routes

| Method and path | Response / behavior |
| --- | --- |
| `GET /` | Existing `{success,message,data:{service,environment,docs,openapi,health}}` service envelope |
| `GET /health` | Existing raw `{status:"ok"}` |
| `GET /api/v1/health` | Existing raw `{status:"ok"}` |
| `GET /api/v1/metadata/datasets` | Common `{success,message,data:{datasets:[...]}}` envelope, with synthetic, WDI and WHO snapshot classification, coverage and limitations |
| `GET /api/v1/analytics/country-indicators` | Common envelope with dataset classification, frequency, applied filters, count and annual records |
| `GET /api/v1/analytics/observations` | Paginated, filtered rows from the committed synthetic quarterly panel |
| `GET /api/v1/analytics/country-comparison` | Precomputed country summaries and their existing methodology definitions |
| `GET /api/v1/analytics/decision-support` | Existing synthetic risk-band prompts, labelled non-prescriptive |
| `GET /api/v1/predictions/icu` | Historical 2025 Q1 synthetic forecast snapshot and committed evaluation artifacts; no current forecast |
| `GET /api/v1/analytics/who-admissions/countries` | ISO-3 country list present in the WHO weekly admissions snapshot |
| `GET /api/v1/analytics/who-admissions` | Country-filtered weekly admissions; null observations remain null and reporting gaps are counted |

Country indicator query parameters: optional `iso3` (3 ASCII letters), optional `indicator_code`, `start_year` and `end_year` (defaults 2018 and 2024). Inverted years return 422. A missing snapshot returns 503 with an acquisition instruction. No matching rows return an empty list. The envelope data has `dataset_id`, `classification`, `frequency`, `source_metadata` (source, retrieval timestamp, license and manifest path), `coverage`, applied `filters`, `count` and `items`. Each item has `iso3`, `country_name`, `year`, `indicator_code`, `indicator_name`, `value`, `unit`, `frequency`, `source` and nullable `observation_status`.

Example: `GET /api/v1/analytics/country-indicators?iso3=KEN&indicator_code=SH.MED.BEDS.ZS&start_year=2018&end_year=2024`.

Synthetic observations accept `country_name`, `start_year`, `end_year`, `page` and `page_size` (maximum 12,000). The response records synthetic classification, quarterly frequency, source file, filters, coverage and pagination. Country comparison data is the existing precomputed artifact; its indicator periods and methodology are not recalculated by the requested year range. The prediction route accepts `country_name` and `horizon_quarters=1` only. It returns the historical 2024 Q4 → 2025 Q1 forecast and the committed holdout/walk-forward metrics; confidence intervals are explicitly null.

WHO admissions requires `iso3`; optional `start_year`, `end_year` and `measure` support 7- or 28-day hospital/ICU admissions fields. The response unit is reported admissions, not occupancy. Every source week in the selected range is returned, including null values; `coverage.reporting_gaps` counts weeks without a value for the selected measure. Source and retrieval metadata are included.

## Scope and limitations

The API serves committed versioned artifacts and does not load/train the model at request time. The prediction route is a historical synthetic demonstration, not a live or current forecast; it supports one quarter only. CORS uses `CORS_ORIGINS` (default includes localhost Vite and port 3000).
