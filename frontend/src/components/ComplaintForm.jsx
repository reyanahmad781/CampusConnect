import { useState } from 'react'
import { api } from '../api'

export default function ComplaintForm({ onSaved }) {
  const [message, setMessage] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit(e) {
    e.preventDefault()
    const form = e.target
    setBusy(true); setMessage('')
    try {
      await api('/complaints', { method: 'POST', body: new FormData(form) })
      form.reset()
      setMessage('Complaint submitted.')
      onSaved()
    } catch (err) { setMessage(err.message) }
    setBusy(false)
  }

  return (
    <form onSubmit={submit} className="panel grid gap-3 sm:grid-cols-2">
      <h2 className="text-xl font-semibold sm:col-span-2">Report a problem</h2>
      <input name="title" required minLength={4} maxLength={120} placeholder="Short title" className="field" />
      <select name="category" aria-label="Category" className="field">
        {['Hostel', 'Classroom', 'Library', 'Canteen', 'IT and Wi-Fi', 'Other'].map((c) => <option key={c}>{c}</option>)}
      </select>
      <textarea name="description" required minLength={10} maxLength={2000} rows={3} placeholder="What happened, and where?" className="field sm:col-span-2" />
      <label className="text-sm">Photo (optional, up to 5 MB)
        <input type="file" name="image" accept="image/jpeg,image/png,image/webp" className="mt-1 block w-full" />
      </label>
      <button className="btn self-end" disabled={busy}>{busy ? 'Submitting…' : 'Submit complaint'}</button>
      {message && <p role="status" className="text-sm sm:col-span-2">{message}</p>}
    </form>
  )
}
