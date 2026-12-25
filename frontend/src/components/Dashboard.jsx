import { useEffect, useState } from 'react'
import { api } from '../api'
import Analytics from './Analytics'
import ComplaintCard from './ComplaintCard'
import ComplaintForm from './ComplaintForm'

export default function Dashboard({ user, onLogout }) {
  const [items, setItems] = useState(null)
  const [staff, setStaff] = useState([])
  const [filter, setFilter] = useState('all')
  const [tab, setTab] = useState('complaints')
  const [error, setError] = useState('')

  async function load() {
    try {
      setItems(await api('/complaints'))
      if (user.role === 'admin') setStaff(await api('/admin/staff'))
      setError('')
    } catch (e) { e.status === 401 ? onLogout() : setError(e.message) }
  }
  useEffect(() => {
    load()
    const timer = setInterval(load, 15000) // keep statuses fresh
    return () => clearInterval(timer)
  }, [])

  const shown = items?.filter((c) => filter === 'all' || c.status === filter)

  return (
    <div>
      <header className="flex flex-wrap items-center justify-between gap-3 bg-ink px-5 py-4 text-white">
        <h1 className="text-xl font-extrabold">CampusConnect</h1>
        <div className="flex items-center gap-4 text-sm">
          <span>{user.name}, <span className="capitalize">{user.role}</span></span>
          <button onClick={onLogout} className="cursor-pointer underline">Log out</button>
        </div>
      </header>
      <main className="mx-auto max-w-5xl space-y-4 p-4">
        {user.role === 'admin' && (
          <nav className="flex gap-2">
            {['complaints', 'analytics'].map((t) => (
              <button key={t} onClick={() => setTab(t)} className={`cursor-pointer rounded-md px-4 py-2 capitalize ${tab === t ? 'bg-ink text-white' : 'bg-white'}`}>{t}</button>
            ))}
          </nav>
        )}
        {error && <p role="alert" className="text-red-700">{error}</p>}
        {tab === 'analytics' ? <Analytics /> : (
          <>
            {user.role === 'student' && <ComplaintForm onSaved={load} />}
            <div className="flex items-center justify-between">
              <h2 className="text-2xl font-semibold">{{ student: 'My complaints', staff: 'Assigned to me', admin: 'All complaints' }[user.role]}</h2>
              <select aria-label="Filter by status" value={filter} onChange={(e) => setFilter(e.target.value)} className="field !w-auto">
                {['all', 'pending', 'assigned', 'in_progress', 'resolved', 'rejected'].map((s) => <option key={s} value={s}>{s.replace('_', ' ')}</option>)}
              </select>
            </div>
            {!shown && !error && <p>Loading complaints…</p>}
            {shown?.length === 0 && <p className="panel">No complaints here yet.</p>}
            {shown?.map((c) => <ComplaintCard key={c.id} c={c} role={user.role} staff={staff} onChange={load} />)}
          </>
        )}
      </main>
    </div>
  )
}
