import type { ApiHealth, ApiRoot, CountryIndicatorsResponse } from '../types'
// The fetched backend branch currently supports only GET / and GET /api/v1/health.
// Add analytics/prediction methods only when Member 2 publishes those routes and schemas.
const base = (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000').replace(/\/+$/, '')
export const apiBaseUrl = base
async function get<T>(path: string): Promise<T> {
  const response = await fetch(`${base}${path}`, { headers: { Accept: 'application/json' }, signal: AbortSignal.timeout(5000) })
  if (!response.ok) throw new Error(`Backend returned ${response.status}`)
  return response.json() as Promise<T>
}
export const api = {
  root: () => get<ApiRoot>('/'),
  health: () => get<ApiHealth>('/api/v1/health'),
  countryIndicators: (params: { iso3?: string; startYear?: number; endYear?: number } = {}) => {
    const query = new URLSearchParams({ start_year: String(params.startYear ?? 2018), end_year: String(params.endYear ?? 2024) })
    if (params.iso3) query.set('iso3', params.iso3)
    return get<CountryIndicatorsResponse>(`/api/v1/analytics/country-indicators?${query}`)
  },
}
