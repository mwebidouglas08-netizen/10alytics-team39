export type PageKey = 'overview' | 'resilience' | 'capacity' | 'comparison' | 'predictions' | 'insights'
export interface HealthRow {
  country_name: string; system_name: string; year_quarter: string; year: number; quarter: number; pandemic_phase: string
  icu_occupancy_pct: number; ed_4hr_pct: number; elective_wait_weeks: number; beds_per_1000: number
  health_spend_per_capita_usd: number; respiratory_illness_pct: number; excess_mortality_per_100k: number
  avg_length_of_stay_days: number; readmission_30d_pct: number; population_millions: number
}
export interface CountrySummary {
  country_name: string; icu_pre: number; icu_worst: number; icu_post: number; ed_pre: number; ed_worst: number; ed_post: number
  wait_pre: number; wait_worst: number; wait_post: number; strain_score: number; recovery_share: number; recovery_status: string
  who_region: string; income_group: string; spend_post: number; beds_post: number; efficiency_rank: number; efficiency_residual: number
}
export interface Forecast { system_id: number; system_name: string; country_name: string; based_on_quarter: string; forecast_quarter: string; latest_icu_occupancy_pct: number; predicted_icu_occupancy_pct: number; risk_band: 'normal' | 'elevated' | 'high'; model: string }
export interface ApiHealth { status: string }
export interface ApiRoot {
  success: boolean
  message: string
  data: { service: string; environment: string; docs: string; openapi: string; health: string }
}
