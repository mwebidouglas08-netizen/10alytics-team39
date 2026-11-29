import type { ApiEnvelope, ApiHealth, ApiRoot, CountryIndicatorsResponse, CountryComparisonData, DecisionPrompts, PredictionData, SyntheticObservationsData, WhoAdmissionsData, WhoCountry } from '../types'

// Empty means same-origin. Vite proxies /api to FastAPI during local development,
// which also lets phones reach the backend through the developer machine's LAN IP.
const base = (import.meta.env.VITE_API_BASE_URL ?? '').trim().replace(/\/+$/, '')
export const apiBaseUrl = base

async function get<T>(path: string): Promise<T> {
  let response: Response
  try {
    response = await fetch(`${base}${path}`, {
      headers: { Accept: 'application/json' },
      signal: AbortSignal.timeout(20000),
    })
  } catch (error) {
    const target = base || (typeof window === 'undefined' ? 'the current origin' : window.location.origin)
    if (error instanceof DOMException && error.name === 'TimeoutError') {
      throw new Error(`The HealthPulse API at ${target} took too long to respond. Check that the backend is running and try again.`)
    }
    if (error instanceof TypeError) {
      throw new Error(`Could not connect to the HealthPulse API at ${target}. For local development, start FastAPI from the repository root with ".venv\\Scripts\\python.exe -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000". If this is a deployed frontend, set VITE_API_BASE_URL to a backend URL reachable from this browser.`)
    }
    throw error
  }
  if (!response.ok) {
    let detail = `Backend returned ${response.status}`
    try { const body = await response.json(); detail = typeof body.detail === 'string' ? body.detail : detail } catch { /* response has no JSON detail */ }
    throw new Error(detail)
  }
  return response.json() as Promise<T>
}

function query(params: Record<string, string | number | undefined>) {
  const search = new URLSearchParams()
  Object.entries(params).forEach(([key, value]) => { if (value !== undefined) search.set(key, String(value)) })
  return search.toString()
}

export const api = {
  root: () => get<ApiRoot>('/'),
  health: () => get<ApiHealth>('/api/v1/health'),
  observations: (params: { countryName?: string; startYear?: number; endYear?: number; page?: number; pageSize?: number } = {}) =>
    get<ApiEnvelope<SyntheticObservationsData>>(`/api/v1/analytics/observations?${query({ country_name: params.countryName, start_year: params.startYear ?? 2018, end_year: params.endYear ?? 2024, page: params.page ?? 1, page_size: params.pageSize ?? 10000 })}`),
  countryComparison: () => get<ApiEnvelope<CountryComparisonData>>('/api/v1/analytics/country-comparison'),
  predictions: (params: { countryName?: string } = {}) =>
    get<ApiEnvelope<PredictionData>>(`/api/v1/predictions/icu?${query({ country_name: params.countryName, horizon_quarters: 1 })}`),
  decisionSupport: () => get<ApiEnvelope<DecisionPrompts>>('/api/v1/analytics/decision-support'),
  whoCountries: () => get<ApiEnvelope<{items:WhoCountry[]}>>('/api/v1/analytics/who-admissions/countries'),
  whoAdmissions: (params: { iso3:string; startYear:number; endYear:number; measure:string }) =>
    get<ApiEnvelope<WhoAdmissionsData>>(`/api/v1/analytics/who-admissions?${query({ iso3: params.iso3, start_year: params.startYear, end_year: params.endYear, measure: params.measure })}`),
  countryIndicators: (params: { iso3?: string; startYear?: number; endYear?: number } = {}) =>
    get<CountryIndicatorsResponse>(`/api/v1/analytics/country-indicators?${query({ start_year: params.startYear ?? 2018, end_year: params.endYear ?? 2024, iso3: params.iso3 })}`),
}
