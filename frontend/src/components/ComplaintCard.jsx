import { useState } from 'react'
import { api } from '../api'

const STEPS = ['pending', 'assigned', 'in_progress', 'resolved']
const label = (s) => s.replace('_', ' ')

export default function ComplaintCard({ c, role, staff, onChange }) {
  const [note, setNote] = useState('')
  const [photo, setPhoto] = useState(null)
  const [error, setError] = useState('')
  const open = !['resolved', 'rejected'].includes(c.status)
  const next = { assigned: 'in_progress', in_progress: 'resolved' }[c.status]

  async function run(task) {
    setError('')
    try { await task() } catch (e) { setError(e.message) }
  }
  const update = (path, body) => run(async () => {
    await api(path, { method: 'PATCH', body })
    setNote('')
    onChange()
  })
  const setStatus = (status) => update(`/complaints/${c.id}/status`, { status, note })
  const showPhoto = () => run(async () => setPhoto(URL.createObjectURL(await api(`/complaints/${c.id}/image`, { blob: true }))))

  return (
    <article className="panel space-y-3">
      <div>
        <h3 className="text-lg font-semibold">#{c.id} {c.title}</h3>
        <p className="text-sm text-slate-500">{c.category}, by {c.student} on {new Date(c.created_at).toLocaleDateString()}. {c.staff ? `Handled by ${c.staff}.` : 'Not assigned.'}</p>
      </div>
      <p className="break-words">{c.description}</p>
      {c.status === 'rejected' ? <p className="font-semibold text-red-700">Rejected</p> : (
        <ol className="grid grid-cols-4 gap-1 text-xs capitalize" aria-label={`Status: ${label(c.status)}`}>
          {STEPS.map((s, i) => (
            <li key={s} className={`border-t-4 pt-1 ${i <= STEPS.indexOf(c.status) ? 'border-brand font-semibold' : 'border-slate-200 text-slate-400'}`}>{label(s)}</li>
          ))}
        </ol>
      )}
      {c.has_image && (photo ? <img src={photo} alt="Attached to complaint" className="max-h-72 max-w-full rounded-md" />
        : <button onClick={showPhoto} className="cursor-pointer text-sm text-brand underline">View photo</button>)}
      <details className="text-sm">
        <summary className="cursor-pointer">History</summary>
        {c.updates.map((u, i) => <p key={i} className="mt-1">{new Date(u.at).toLocaleString()}: {label(u.status)} by {u.by}{u.note && ` (${u.note})`}</p>)}
      </details>
      {open && role !== 'student' && (
        <div className="flex flex-wrap gap-2 border-t border-slate-200 pt-3">
          {role === 'admin' && (
            <select aria-label="Assign to staff" value={c.staff_id || ''} onChange={(e) => update(`/admin/complaints/${c.id}/assign`, { staff_id: Number(e.target.value) })} className="field !w-auto">
              <option value="" disabled>Assign to…</option>
              {staff.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
            </select>
          )}
          {(role === 'staff' || c.status !== 'in_progress') && <input value={note} onChange={(e) => setNote(e.target.value)} maxLength={500} placeholder="Note (optional)" className="field !w-auto flex-1" />}
          {role === 'staff' && next && <button className="btn" onClick={() => setStatus(next)}>{next === 'resolved' ? 'Mark resolved' : 'Start work'}</button>}
          {role === 'admin' && c.status !== 'in_progress' && <button className="btn !bg-red-700" onClick={() => setStatus('rejected')}>Reject</button>}
        </div>
      )}
      {error && <p role="alert" className="text-sm text-red-700">{error}</p>}
    </article>
  )
}
