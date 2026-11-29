# API documentation

Base URL defaults to `http://localhost:8000`. The frontend configures this with `VITE_API_BASE_URL`.

## Implemented routes

| Method and path | Response / behavior |
| --- | --- |
| `GET /` | Existing `{success,message,data:{service,environment,docs,openapi,health}}` service envelope |
| `GET /health` | Existing raw `{status:"ok"}` |
| `GET /api/v1/health` | Existing raw `{status:"ok"}` |
| `GET /api/v1/metadata/datasets` | Common `{success,message,data:{datasets:[...]}}` envelope, with synthetic, WDI and WHO snapshot classification, coverage and limitations |
| `GET /api/v1/analytics/country-indicators` | Common envelope with dataset classification, frequency, applied filters, count and annual records |

Country indicator query parameters: optional `iso3` (3 ASCII letters), optional `indicator_code`, `start_year` and `end_year` (defaults 2018 and 2024). Inverted years return 422. A missing snapshot returns 503 with an acquisition instruction. No matching rows return an empty list. The envelope data has `dataset_id`, `classification`, `frequency`, `source_metadata` (source, retrieval timestamp, license and manifest path), `coverage`, applied `filters`, `count` and `items`. Each item has `iso3`, `country_name`, `year`, `indicator_code`, `indicator_name`, `value`, `unit`, `frequency`, `source` and nullable `observation_status`.

Example: `GET /api/v1/analytics/country-indicators?iso3=KEN&indicator_code=SH.MED.BEDS.ZS&start_year=2018&end_year=2024`.

## Not implemented

No analytics routes exist for the synthetic quarterly panel, no WHO observations route exists, no prediction route exists, and no backend model is loaded. The frontend retains its local synthetic view and historical forecast artifact. WHO metadata is disclosed but not served as chart data. Do not advertise a live prediction service until the backend publishes and tests that contract. CORS uses `CORS_ORIGINS` (default includes localhost Vite and port 3000).
