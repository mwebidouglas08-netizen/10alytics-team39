import { useEffect, useMemo, useState } from 'react'
import { Activity, AlertCircle, Database, Download, RefreshCw } from 'lucide-react'
import { CartesianGrid, Line, LineChart, ResponsiveContainer, Scatter, ScatterChart, Tooltip, XAxis, YAxis } from 'recharts'
import { api } from '../api/client'
import type { CountryIndicator } from '../types'

const definitions: Record<string, string> = {
  'SH.XPD.CHEX.PP.CD': 'Health spending per person, PPP current international dollars',
  'SH.XPD.CHEX.PC.CD': 'Health spending per person, current US dollars',
  'SH.MED.BEDS.ZS': 'Hospital beds per 1,000 people',
  'SH.MED.PHYS.ZS': 'Physicians per 1,000 people',
  'SH.MED.NUMW.P3': 'Nurses and midwives per 1,000 people',
  'SH.XPD.CHEX.GD.ZS': 'Health spending as a percentage of GDP',
}

export default function CountryIndicators() {
  const [items, setItems] = useState<CountryIndicator[]>([])
  const [iso3, setIso3] = useState('KEN')
  const [indicator, setIndicator] = useState('SH.XPD.CHEX.PP.CD')
  const [resourceCode, setResourceCode] = useState('SH.MED.BEDS.ZS')
  const [alignedYear, setAlignedYear] = useState(2022)
  const [start, setStart] = useState(2018)
  const [end, setEnd] = useState(2024)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [loaded, setLoaded] = useState(false)
  const [retrievedAt, setRetrievedAt] = useState('')
  const load = async () => {
    setLoading(true); setError('')
    try { const response = await api.countryIndicators(); setItems(response.data.items); setRetrievedAt(response.data.source_metadata.retrieved_at_utc ?? ''); setLoaded(true) }
    catch (e) { setError(e instanceof Error ? e.message : 'Unable to load World Bank indicators') }
    finally { setLoading(false) }
  }
  useEffect(() => { void load() }, [])
  const countries = useMemo(() => [...new Map(items.map(r => [r.iso3, r.country_name])).entries()].sort((a,b)=>a[1].localeCompare(b[1])), [items])
  const rows = items.filter(row => row.iso3 === iso3 && row.indicator_code === indicator && row.year >= Math.min(start,end) && row.year <= Math.max(start,end)).sort((a,b)=>a.year-b.year)
  const chartRows = Array.from({ length: Math.abs(end - start) + 1 }, (_, index) => {
    const year = Math.min(start, end) + index
    return { year, value: rows.find(row => row.year === year)?.value ?? null }
  })
  const aligned = useMemo(() => {
    const byCountry = new Map<string, { iso3: string; country_name: string; spend?: number; resource?: number }>()
    for (const row of items) if (row.year === alignedYear && (row.indicator_code === 'SH.XPD.CHEX.PP.CD' || row.indicator_code === resourceCode)) {
      const point = byCountry.get(row.iso3) ?? { iso3: row.iso3, country_name: row.country_name }
      if (row.indicator_code === 'SH.XPD.CHEX.PP.CD') point.spend = row.value
      else point.resource = row.value
      byCountry.set(row.iso3, point)
    }
    return [...byCountry.values()].filter(point => Number.isFinite(point.spend) && Number.isFinite(point.resource))
  }, [items, alignedYear, resourceCode])
  const download = () => {
    const fields = ['iso3','country_name','year','indicator_code','indicator_name','value','unit','frequency','source']
    const csv = [fields.join(','), ...rows.map(row => fields.map(key => JSON.stringify(row[key as keyof CountryIndicator] ?? '')).join(','))].join('\n')
    const url = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8' }))
    const link = document.createElement('a'); link.href = url; link.download = `healthpulse-wdi-${iso3}-${indicator}.csv`; document.body.appendChild(link); link.click(); link.remove(); setTimeout(() => URL.revokeObjectURL(url), 1000)
  }
  return <>
    <div className="section-intro compact"><span>REAL-WORLD · WORLD BANK WDI</span><h2>Country indicators, with coverage intact.</h2><p>Annual national observations from the World Development Indicators. This real-data mode is separate from fictional quarterly operational systems.</p></div>
    <section className="filterbar"><div className="filter-left">
      <label className="filter-control"><span>COUNTRY · ISO-3</span><select value={iso3} onChange={e=>setIso3(e.target.value)}>{countries.map(([code,name])=><option key={code} value={code}>{name} · {code}</option>)}{!countries.some(([code])=>code===iso3)&&<option value={iso3}>{iso3}</option>}</select></label>
      <label className="filter-control"><span>INDICATOR</span><select value={indicator} onChange={e=>setIndicator(e.target.value)}>{Object.entries(definitions).map(([code,name])=><option key={code} value={code}>{name}</option>)}</select></label>
      <label className="filter-control"><span>YEAR RANGE</span><div className="year-select"><select value={start} onChange={e=>setStart(Number(e.target.value))}>{Array.from({length:7},(_,i)=>2018+i).map(y=><option key={y}>{y}</option>)}</select><span>to</span><select value={end} onChange={e=>setEnd(Number(e.target.value))}>{Array.from({length:7},(_,i)=>2018+i).map(y=><option key={y}>{y}</option>)}</select></div></label>
      <button className="button secondary" onClick={()=>void load()} disabled={loading} aria-label="Refresh World Bank snapshot"><RefreshCw size={14}/> Refresh snapshot</button>
    </div><button className="button secondary" onClick={download} disabled={!rows.length}><Download size={14}/> CSV</button></section>
    <div className="data-mode-banner"><Database size={16}/><span><strong>REAL-WORLD SNAPSHOT</strong> · World Bank WDI · annual country data{loaded&&retrievedAt?` · snapshot retrieved ${retrievedAt.slice(0,10)}`:''} · missing values remain visible</span></div>
    {error&&<div className="capacity-banner" role="alert"><AlertCircle size={17}/><div className="api-error-copy"><strong>Country indicator data could not be loaded</strong><p>{error}</p><p>Synthetic values are not substituted.</p></div></div>}
    {loading?<div className="card empty-state">Loading country indicators…</div>:!error&&!rows.length?<div className="card empty-state"><Activity size={20}/> No reported observations for this country, indicator and period.</div>:!error&&<div className="content-grid">
      <section className="chart-card"><div className="card-heading"><div><h2>{definitions[indicator]}</h2><p>{rows[0]?.country_name} · {rows.length} reported annual observations</p></div></div><div className="chart-wrap tall"><ResponsiveContainer width="100%" height="100%"><LineChart data={chartRows} margin={{left:8,right:12,top:8,bottom:8}}><CartesianGrid stroke="#edf1f2"/><XAxis dataKey="year" tick={{fontSize:10,fill:'#829197'}}/><YAxis tick={{fontSize:10,fill:'#829197'}} width={65}/><Tooltip formatter={(value)=>[value==null?'No reported observation':`${String(value)} ${rows[0]?.unit ?? ''}`, 'Reported value']}/><Line type="monotone" dataKey="value" name="Value" stroke="#168b84" strokeWidth={2.5} connectNulls={false} dot={{r:3}}/></LineChart></ResponsiveContainer></div><p className="source-note">Only reported values are plotted; missing years remain chart gaps. Current-price expenditure is not inflation-adjusted and should not be read as real growth.</p></section>
      <section className="card"><div className="card-heading"><div><h2>Reported observations</h2><p>Reference year and source retained per record</p></div></div><div className="table-scroll"><table><thead><tr><th>Year</th><th>Value</th><th>Unit</th><th>Status</th></tr></thead><tbody>{rows.map(row=><tr key={`${row.iso3}-${row.indicator_code}-${row.year}`}><td>{row.year}</td><td>{row.value.toLocaleString(undefined,{maximumFractionDigits:2})}</td><td>{row.unit}</td><td>{row.observation_status||'Reported'}</td></tr>)}</tbody></table></div></section>
    </div>}
    <section className="card"><div className="card-heading"><div><h2>Interpretation and limits</h2><p>Context for these national indicators</p></div></div><div className="info-box"><Activity size={15}/><span>Coverage varies by indicator and country. PPP current international dollars help compare purchasing power at a point in time; these current-price series are not constant-price trends. Annual expenditure, beds and workforce density do not measure quarterly ICU occupancy. Workforce density does not measure staff availability or adequacy. Source: World Bank WDI; original indicator definitions and sources are retained with the data.</span></div></section>
    <section className="card"><div className="card-heading"><div><h2>Resource context · aligned-year comparison</h2><p>Health expenditure PPP per capita against a national resource density indicator</p></div></div>
      <div className="filter-left"><label className="filter-control"><span>REFERENCE YEAR</span><select value={alignedYear} onChange={e=>setAlignedYear(Number(e.target.value))}>{Array.from({length:7},(_,i)=>2018+i).map(y=><option key={y}>{y}</option>)}</select></label><label className="filter-control"><span>RESOURCE MEASURE</span><select value={resourceCode} onChange={e=>setResourceCode(e.target.value)}><option value="SH.MED.BEDS.ZS">Hospital beds per 1,000 people</option><option value="SH.MED.PHYS.ZS">Physicians per 1,000 people</option><option value="SH.MED.NUMW.P3">Nurses and midwives per 1,000 people</option></select></label>{!loading&&!error&&<span className="coverage">{aligned.length} countries with both values in {alignedYear}</span>}</div>
      {loading?<div className="empty-state">Loading aligned country observations…</div>:error?<div className="empty-state">Resource comparison is unavailable until World Bank indicator data can be loaded.</div>:!aligned.length?<div className="empty-state">No aligned country observations for the selected year and resource measure.</div>:<><div className="chart-wrap tall"><ResponsiveContainer width="100%" height="100%"><ScatterChart margin={{left:12,right:18,top:10,bottom:16}}><CartesianGrid stroke="#edf1f2"/><XAxis type="number" dataKey="spend" name="Health expenditure PPP per capita" unit=" intl$" tick={{fontSize:9,fill:'#829197'}}/><YAxis type="number" dataKey="resource" name={definitions[resourceCode]} tick={{fontSize:9,fill:'#829197'}}/><Tooltip formatter={(value:number,name:string)=>[Number(value).toLocaleString(undefined,{maximumFractionDigits:2}),name]} labelFormatter={(_:unknown,payload:unknown[])=>{const point=(payload?.[0] as {payload?:{country_name?:string}}|undefined)?.payload;return point?.country_name??'Country'}}/><Scatter name="Country observations" data={aligned} fill="#168b84" fillOpacity={0.72}/></ScatterChart></ResponsiveContainer></div><p className="source-note">Each point uses both source values reported for the same country and year. This is a descriptive cross-country association, not an efficiency score or evidence that expenditure causes resource density. Current PPP expenditure is for purchasing-power comparison, not inflation-adjusted growth.</p></>}
    </section>
  </>
}
