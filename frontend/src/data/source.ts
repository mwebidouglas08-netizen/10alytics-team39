import type { HealthRow, CountrySummary, Forecast } from '../types'
import { parseCsv } from '../utils/csv'
import countriesRaw from './country_strain_recovery.csv?raw'
import forecastsJson from './predictions_next_quarter.json'
import metricsJson from './metrics.json'
import extrasJson from './extras_metrics.json'
import recommendationsJson from './recommendations_by_band.json'
import walkforwardEvaluationJson from './walkforward_evaluation.json'

const numberFields = ['year','quarter','icu_occupancy_pct','ed_4hr_pct','elective_wait_weeks','beds_per_1000','health_spend_per_capita_usd','respiratory_illness_pct','excess_mortality_per_100k','avg_length_of_stay_days','readmission_30d_pct','population_millions']
export function parseHistory(historyRaw:string): HealthRow[] { return parseCsv<Record<string,string>>(historyRaw).map(row => {
  const parsed = { ...row } as unknown as HealthRow
  for (const field of numberFields) (parsed as unknown as Record<string, unknown>)[field] = Number(row[field])
  return parsed
}) }
export const countrySummary: CountrySummary[] = parseCsv<Record<string,string>>(countriesRaw).map(row => Object.fromEntries(Object.entries(row).map(([k,v]) => [k, ['country_name','recovery_status','who_region','income_group'].includes(k) ? v : Number(v)])) as unknown as CountrySummary)
export const forecastPayload = forecastsJson as { generated_from: string; model: string; note: string; risk_band_rule: string; predictions: Forecast[] }
export const forecasts = forecastPayload.predictions
export const modelMetrics = metricsJson as { results: Record<string,{MAE:number;RMSE:number;R2:number}>;best:string;acute_vs_pre_mean_pp:number }
export const walkMetrics = extrasJson as { walkforward: { folds:number;summary:{mean_RMSE:Record<string,number>;mean_MAE:Record<string,number>};by_target_phase:Record<string,Record<string,number>> };stress_test:{table:Record<string,Record<string,number>>} }
export const walkforwardEvaluation = walkforwardEvaluationJson as { folds:number;target_start:string;target_end:string;model_summary:Record<string,{mean_fold_rmse_pp:number}>;pooled_out_of_fold_metrics:Record<string,{mae_pp:number;rmse_pp:number;r2:number}> }
export const recommendations = recommendationsJson as { note:string;bands:Record<string,{label:string;message:string;recommendations:string[]}>;strategic_notes:string[] }
