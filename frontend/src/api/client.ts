import type { ApiEnvelope, ApiHealth, ApiRoot, CountryIndicatorsResponse, CountryComparisonData, DecisionPrompts, PredictionData, SyntheticObservationsData, WhoAdmissionsData, WhoCountry } from '../types'

// Same-origin URLs must remain relative so Vite's local API proxy can handle them.
const configuredBase = (import.meta.env.VITE_API_BASE_URL ?? '').trim().replace(/\/+$/, '')
const proxyTarget = (import.meta.env.VITE_API_PROXY_TARGET || 'http://127.0.0.1:8000').trim().replace(/\/+$/, '')
const base = (() => {
  if (!configuredBase) return ''
  try {
    return new URL(configuredBase, window.location.origin).origin === window.location.origin ? '' : configuredBase
  } catch {
    return configuredBase
  }
})()
export const apiBaseUrl = base

function connectionError() {
  const endpoint = base || (import.meta.env.DEV ? proxyTarget : '')
  const target = endpoint ? ` at ${endpoint}` : ''
  const guidance = import.meta.env.DEV && !base
    ? 'Start FastAPI from the repository root using the command in frontend/README.md, then retry.'
    : 'Check that the API service and its proxy are available.'
  return new Error(`Could not connect to the HealthPulse API${target}. ${guidance}`)
}

async function get<T>(path: string): Promise<T> {
  let response: Response
  try {
    response = await fetch(`${base}${path}`, {
      headers: { Accept: 'application/json' },
      signal: AbortSignal.timeout(20000),
    })
  } catch (error) {
    if (error instanceof DOMException && error.name === 'TimeoutError') {
      throw new Error('HealthPulse data is taking longer than expected. Please try again shortly.')
    }
    if (error instanceof TypeError) {
      throw connectionError()
    }
    throw error
  }
  if (response.status === 502 || response.status === 504) throw connectionError()
  if (response.status === 500 && !base && !(await response.clone().text()).trim()) throw connectionError()
  if (!response.ok) {
    let detail = `HealthPulse data could not be loaded (${response.status}). Please try again.`
    try { const body = await response.json(); detail = typeof body.detail === 'string' ? body.detail : detail } catch { /* response has no JSON detail */ }
    throw new Error(detail)
  }
  try {
    return await response.json() as T
  } catch (error) {
    if (error instanceof SyntaxError) {
      throw new Error('The HealthPulse API returned a non-JSON response. Check that /api requests are routed to FastAPI.')
    }
    throw error
  }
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
