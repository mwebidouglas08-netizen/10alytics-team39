import { useEffect, useMemo, useState } from 'react'
import { AlertCircle, Activity, Download, RefreshCw } from 'lucide-react'
import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { api } from '../api/client'
import type { WhoAdmissionsData, WhoCountry } from '../types'

const measures = [
  ['Covid_new_icu_admissions_last_7days', 'New ICU admissions · preceding 7 days'],
  ['Covid_new_hospitalizations_last_7days', 'New hospital admissions · preceding 7 days'],
  ['Covid_new_icu_admissions_last_28days', 'New ICU admissions · preceding 28 days'],
  ['Covid_new_hospitalizations_last_28days', 'New hospital admissions · preceding 28 days'],
] as const
const years = [2020, 2021, 2022, 2023, 2024, 2025, 2026]

export default function WhoAdmissions() {
  const [countries, setCountries] = useState<WhoCountry[]>([])
  const [iso3, setIso3] = useState('GRC')
  const [measure, setMeasure] = useState<string>(measures[0][0])
  const [startYear, setStartYear] = useState(2020)
  const [endYear, setEndYear] = useState(2026)
  const [result, setResult] = useState<WhoAdmissionsData | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    api.whoCountries().then(response => {
      setCountries(response.data.items)
      if (!response.data.items.some(country => country.iso3 === iso3)) setIso3(response.data.items[0]?.iso3 ?? '')
      if (!response.data.items.length) { setError('The WHO snapshot contains no country codes.'); setLoading(false) }
    }).catch(reason => { setError(reason instanceof Error ? reason.message : 'Unable to load WHO country list'); setLoading(false) })
  }, [])

  const load = async () => {
    if (!iso3) return
    setLoading(true); setError('')
    try {
      const response = await api.whoAdmissions({ iso3, startYear: Math.min(startYear, endYear), endYear: Math.max(startYear, endYear), measure })
      setResult(response.data)
    } catch (reason) { setError(reason instanceof Error ? reason.message : 'Unable to load WHO admissions observations') }
    finally { setLoading(false) }
  }
  useEffect(() => { if (countries.length) void load() }, [iso3, countries.length])
  const chartData = useMemo(() => result?.items.map(point => ({ ...point, reported: point.value })) ?? [], [result])
  const exportCsv = () => {
    if (!result?.items.length) return
    const lines = ['iso3,country_name,who_region,week_start,measure,reported_admissions', ...result.items.map(row => [row.iso3,row.country_name,row.who_region,row.week_start,measure,row.value ?? ''].map(value => `"${String(value).replace(/"/g,'""')}"`).join(','))]
    const url = URL.createObjectURL(new Blob([lines.join('\n')], { type: 'text/csv;charset=utf-8' }))
    const link = document.createElement('a'); link.href = url; link.download = `healthpulse-who-admissions-${iso3}-${startYear}-${endYear}.csv`; document.body.appendChild(link); link.click(); link.remove(); setTimeout(() => URL.revokeObjectURL(url), 1000)
  }
  const measureLabel = measures.find(([key]) => key === measure)?.[1] ?? 'Reported admissions'

  return <>
    <div className="section-intro compact"><span>REAL-WORLD · WHO COVID-19 DASHBOARD</span><h2>Admissions reporting, by country and week.</h2><p>Explore reported COVID-19 hospital and ICU admissions. Admissions count new entries over a stated period; they are not ICU patient burden, bed occupancy, or staffed capacity.</p></div>
    <section className="filterbar"><div className="filter-left">
      <label className="filter-control"><span>COUNTRY · ISO-3</span><select value={iso3} onChange={event => setIso3(event.target.value)}>{countries.map(item => <option key={item.iso3} value={item.iso3}>{item.country_name} · {item.iso3}</option>)}</select></label>
      <label className="filter-control who-measure"><span>ADMISSIONS MEASURE</span><select value={measure} onChange={event => setMeasure(event.target.value)}>{measures.map(([key,label]) => <option key={key} value={key}>{label}</option>)}</select></label>
      <label className="filter-control"><span>YEAR RANGE</span><div className="year-select"><select value={startYear} onChange={event => setStartYear(Number(event.target.value))}>{years.map(year => <option key={year}>{year}</option>)}</select><span>to</span><select value={endYear} onChange={event => setEndYear(Number(event.target.value))}>{years.map(year => <option key={year}>{year}</option>)}</select></div></label>
      <button className="button secondary" onClick={() => void load()} disabled={loading}><RefreshCw size={14}/> Apply</button>
    </div><button className="button secondary" onClick={exportCsv} disabled={!result?.items.length}><Download size={14}/> CSV</button></section>
    <div className="data-mode-banner"><Activity size={16}/><span><strong>REAL-WORLD WEEKLY ADMISSIONS</strong> · WHO dashboard snapshot · observations through 8 Nov 2026 · null weeks remain gaps</span></div>
    {error && <div className="capacity-banner" role="alert"><AlertCircle size={17}/><div className="api-error-copy"><strong>WHO admissions could not be loaded</strong><p>{error}</p></div></div>}
    {loading ? <div className="card empty-state">Loading country admissions history…</div> : result && <>
      <div className="metrics-grid three"><div className="metric-card"><div className="metric-top"><span>Reported weeks</span></div><div className="metric-value">{result.coverage.reported_weeks}<small>weeks</small></div><div className="metric-detail">with a reported value</div></div><div className="metric-card"><div className="metric-top"><span>Reporting gaps</span></div><div className="metric-value">{result.coverage.reporting_gaps}<small>weeks</small></div><div className="metric-detail">missing stays missing</div></div><div className="metric-card"><div className="metric-top"><span>Selected coverage</span></div><div className="metric-value">{result.coverage.start?.slice(0,4) ?? '—'}<small>– {result.coverage.end?.slice(0,4) ?? '—'}</small></div><div className="metric-detail">{result.coverage.country_name} · weekly series</div></div></div>
      {!result.count ? <div className="card empty-state">No weekly records exist for this country in the selected years.</div> : result.coverage.reported_weeks === 0 ? <div className="card empty-state"><Activity size={20}/> No admissions values were reported for this country, measure and period. All {result.coverage.reporting_gaps} weeks remain marked as reporting gaps.</div> : <section className="chart-card"><div className="card-heading"><div><h2>{result.coverage.country_name} · {measureLabel}</h2><p>Reported admissions · per preceding {measure.includes('28days') ? '28' : '7'} days · {result.count} weekly records</p></div></div><div className="chart-wrap tall"><ResponsiveContainer width="100%" height="100%"><LineChart data={chartData} margin={{left:8,right:16,top:8,bottom:8}}><CartesianGrid stroke="#edf1f2"/><XAxis dataKey="week_start" tick={{fontSize:10,fill:'#829197'}} minTickGap={32}/><YAxis tick={{fontSize:10,fill:'#829197'}} width={55} allowDecimals={false}/><Tooltip labelFormatter={value => `Week beginning ${String(value)}`} formatter={(value) => [value == null ? 'No report' : `${String(value)} admissions`, 'Reported count']}/><Line type="monotone" dataKey="reported" name="Admissions" stroke="#168b84" strokeWidth={2.3} connectNulls={false} dot={false} activeDot={{r:4}}/></LineChart></ResponsiveContainer></div><p className="source-note">Null weeks are shown as chart breaks and excluded from reported-week counts. WHO reporting completeness and definitions vary by country and over time; some admissions may be incidental. Admissions do not measure occupancy or capacity.</p></section>}
      <section className="card"><div className="card-heading"><div><h2>Source and reporting context</h2><p>Snapshot retrieved {result.source_metadata.retrieved_at_utc.slice(0,10)}</p></div></div><div className="info-box"><Activity size={15}/><span>Source: {result.source_metadata.source}. WHO documents date of admission, but country reporting systems, completeness and definitions vary; gaps are preserved. These weekly admissions are separate from synthetic quarterly occupancy data and are not used in its forecast.</span></div></section>
    </>}
  </>
}
