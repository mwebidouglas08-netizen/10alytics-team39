import { Activity, LayoutDashboard, HeartPulse, BedDouble, Globe2, Sparkles, Lightbulb, ChevronLeft, Menu, Earth, Stethoscope } from 'lucide-react'
import type { PageKey } from '../types'
const items: {id:PageKey;label:string;icon:typeof Activity}[] = [
  {id:'overview',label:'Global overview',icon:LayoutDashboard},{id:'resilience',label:'System resilience',icon:HeartPulse},
  {id:'capacity',label:'Capacity & workforce',icon:BedDouble},{id:'comparison',label:'Country comparison',icon:Globe2},
  {id:'predictions',label:'AI predictions',icon:Sparkles},{id:'insights',label:'Decision support',icon:Lightbulb},
  {id:'realdata',label:'Country indicators',icon:Earth},{id:'admissions',label:'WHO admissions',icon:Stethoscope},
]
export const pageTitles:Record<PageKey,string> = Object.fromEntries(items.map(i=>[i.id,i.label])) as Record<PageKey,string>
export default function Sidebar({page,onChange,collapsed,onToggle}:{page:PageKey;onChange:(p:PageKey)=>void;collapsed:boolean;onToggle:()=>void}) {
  return <aside className={`sidebar ${collapsed?'collapsed':''}`}><div className="brand"><div className="brand-mark"><Activity size={21}/></div><div className="brand-text"><strong>HealthPulse<span> AI</span></strong><small>GLOBAL HEALTH INTELLIGENCE</small></div><button className="collapse" onClick={onToggle} aria-label="Collapse navigation"><ChevronLeft size={17}/></button></div>
  <div className="workspace-label">WORKSPACE</div><nav>{items.map(({id,label,icon:Icon})=><button key={id} className={`nav-item ${page===id?'active':''}`} onClick={()=>onChange(id)} title={label} aria-label={label}><Icon size={18}/><span>{label}</span>{page===id&&<i/>}</button>)}</nav>
  <div className="sidebar-bottom"><div className="dataset-card"><div className="dataset-icon"><Activity size={15}/></div><div><strong>Demo dataset</strong><small>32 country labels · 212 systems</small></div></div><div className="profile"><div className="avatar">HP</div><div><strong>HealthPulse team</strong><small>Hackathon workspace</small></div><button className="mobile-menu" onClick={onToggle} aria-label="Toggle menu"><Menu size={17}/></button></div></div></aside>
}
