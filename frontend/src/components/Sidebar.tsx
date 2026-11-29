import { Activity, LayoutDashboard, HeartPulse, BedDouble, Globe2, Sparkles, Lightbulb, ChevronLeft, Earth, Stethoscope } from 'lucide-react'
import type { PageKey } from '../types'
const items: {id:PageKey;label:string;icon:typeof Activity}[] = [
  {id:'overview',label:'Health system overview',icon:LayoutDashboard},{id:'resilience',label:'Resilience & recovery',icon:HeartPulse},
  {id:'capacity',label:'Service capacity',icon:BedDouble},{id:'comparison',label:'Country comparison',icon:Globe2},
  {id:'predictions',label:'Forecast evaluation',icon:Sparkles},{id:'insights',label:'Planning signals',icon:Lightbulb},
  {id:'realdata',label:'World Bank indicators',icon:Earth},{id:'admissions',label:'WHO admissions',icon:Stethoscope},
]
export const pageTitles:Record<PageKey,string> = Object.fromEntries(items.map(i=>[i.id,i.label])) as Record<PageKey,string>
export default function Sidebar({page,onChange,collapsed,onToggle}:{page:PageKey;onChange:(p:PageKey)=>void;collapsed:boolean;onToggle:()=>void}) {
  return <aside className={`sidebar ${collapsed?'collapsed':''}`}><div className="brand"><div className="brand-mark"><Activity size={21}/></div><div className="brand-text"><strong>HealthPulse<span> AI</span></strong><small>HEALTH SYSTEM INTELLIGENCE</small></div><button className="collapse" onClick={onToggle} aria-label={collapsed?'Expand navigation':'Collapse navigation'} title={collapsed?'Expand navigation':'Collapse navigation'}><ChevronLeft size={17}/></button></div>
  <div className="workspace-label">INTELLIGENCE</div><nav>{items.map(({id,label,icon:Icon})=><button key={id} className={`nav-item ${page===id?'active':''}`} onClick={()=>onChange(id)} title={label} aria-label={label}><Icon size={18}/><span>{label}</span>{page===id&&<i/>}</button>)}</nav>
  <div className="sidebar-bottom"><div className="dataset-card"><div className="dataset-icon"><Activity size={15}/></div><div><strong>Illustrative data</strong><small>Fictional · 212 systems</small></div></div></div></aside>
}
