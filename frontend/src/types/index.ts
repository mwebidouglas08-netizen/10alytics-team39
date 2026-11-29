export type PageKey = 'overview' | 'resilience' | 'capacity' | 'comparison' | 'predictions' | 'insights' | 'realdata' | 'admissions'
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
export interface DecisionPrompts { note: string; bands: Record<string, {label:string;message:string;recommendations:string[]}>; strategic_notes:string[] }
export interface ApiEnvelope<T> { success:boolean; message:string; data:T }
export interface SyntheticObservationsData { classification:'synthetic'; total:number; page:number; page_size:number; items:HealthRow[] }
export interface CountryComparisonData { classification:'synthetic'; definitions:Record<string,string>; items:CountrySummary[] }
export interface PredictionData {
  classification:'synthetic historical forecast'; model:string; forecast_origin:string; forecast_period:string;
  is_current_forecast:false; note:string; items:Forecast[];
  holdout_metrics:{results:Record<string,{MAE:number;RMSE:number;R2:number}>;best:string};
  walkforward_metrics:{model_summary:Record<string,{mean_fold_rmse_pp:number}>;pooled_out_of_fold_metrics:Record<string,{mae_pp:number;rmse_pp:number;r2:number}>;target_start:string;target_end:string;folds:number};
  additional_metrics:{walkforward:{summary:{mean_RMSE:Record<string,number>;mean_MAE:Record<string,number>}};stress_test:unknown}
}
export interface WhoCountry {iso3:string;country_name:string;who_region:string}
export interface WhoAdmissionPoint {iso3:string;country_name:string;who_region:string;week_start:string;source_date_field:string;value:number|null}
export interface WhoAdmissionsData {
  dataset_id:string;classification:string;frequency:'weekly';measure:string;unit:string;
  source_metadata:{source:string;source_page:string;retrieved_at_utc:string;license:string};
  coverage:{country_name:string;iso3:string;start:string|null;end:string|null;reported_weeks:number;weeks_in_series:number;reporting_gaps:number;limitations:string[]};
  items:WhoAdmissionPoint[];count:number
}
export interface Forecast { system_id: number; system_name: string; country_name: string; based_on_quarter: string; forecast_quarter: string; latest_icu_occupancy_pct: number; predicted_icu_occupancy_pct: number; risk_band: 'normal' | 'elevated' | 'high'; model: string }
export interface ApiHealth { status: string }
export interface ApiRoot {
  success: boolean
  message: string
  data: { service: string; environment: string; docs: string; openapi: string; health: string }
}
export interface CountryIndicator {
  iso3: string; country_name: string; year: number; indicator_code: string; indicator_name: string
  value: number; unit: string; frequency: 'annual'; source: string; observation_status: string | null
}
export interface CountryIndicatorsResponse {
  success: boolean; message: string
  data: { dataset_id: string; classification: 'real-world country indicators'; frequency: 'annual'
    source_metadata: { source: string; retrieved_at_utc: string | null; license: string | null; manifest: string }
    coverage: { period: string; country_count_in_snapshot: number | null }
    filters: { iso3: string | null; indicator_code: string | null; start_year: number; end_year: number }
    count: number; items: CountryIndicator[] }
}
