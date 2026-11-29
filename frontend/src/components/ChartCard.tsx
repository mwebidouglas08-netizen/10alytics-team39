import type { ReactNode } from 'react'
export default function ChartCard({ title, subtitle, children, action }: { title:string; subtitle?:string; children:ReactNode; action?:ReactNode }) {
  return <section className="card chart-card"><div className="card-heading"><div><h2>{title}</h2>{subtitle && <p>{subtitle}</p>}</div>{action}</div>{children}</section>
}
