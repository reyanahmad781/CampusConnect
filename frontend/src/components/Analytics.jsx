import { useEffect, useState } from 'react'
import { api } from '../api'

export default function Analytics() {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  useEffect(() => { api('/admin/analytics').then(setData).catch((e) => setError(e.message)) }, [])
  if (!data) return <p>{error || 'Loading analytics…'}</p>

  const charts = [['By status', data.by_status], ['By category', data.by_category], ['Open work per staff', data.open_by_staff]]
  return (
    <div className="grid gap-4 md:grid-cols-2">
      <div className="panel">
        <p>{data.total} complaints in total</p>
        <p>{data.avg_hours === null ? 'None resolved yet' : `${data.avg_hours} hours average to resolve`}</p>
      </div>
      {charts.map(([title, counts]) => (
        <section key={title} className="panel space-y-2">
          <h3 className="font-semibold">{title}</h3>
          {Object.keys(counts).length === 0 && <p className="text-sm">No data yet.</p>}
          {Object.entries(counts).map(([name, n]) => (
            <div key={name} className="text-sm">
              <div className="flex justify-between capitalize"><span>{name.replace('_', ' ')}</span><span>{n}</span></div>
              <div className="h-2 rounded bg-slate-100"><div className="h-2 rounded bg-brand" style={{ width: `${(n / data.total) * 100}%` }} /></div>
            </div>
          ))}
        </section>
      ))}
    </div>
  )
}
