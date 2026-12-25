import { useState } from 'react'
import { api } from '../api'

export default function AuthPage({ onLogin }) {
  const [isNew, setIsNew] = useState(false)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit(e) {
    e.preventDefault()
    setBusy(true); setError('')
    try {
      const body = Object.fromEntries(new FormData(e.target))
      onLogin(await api(`/auth/${isNew ? 'register' : 'login'}`, { method: 'POST', body }))
    } catch (err) { setError(err.message) }
    setBusy(false)
  }

  return (
    <main className="grid min-h-screen md:grid-cols-2">
      <section className="flex flex-col justify-center bg-ink p-8 text-white md:p-16">
        <h1 className="text-4xl font-extrabold md:text-6xl">CampusConnect</h1>
        <p className="mt-4 max-w-md text-lg text-slate-300">Report a campus problem and see who is fixing it, step by step.</p>
      </section>
      <section className="flex items-center justify-center p-6">
        <form onSubmit={submit} className="panel w-full max-w-sm space-y-3">
          <h2 className="text-2xl font-semibold">{isNew ? 'Create student account' : 'Log in'}</h2>
          {isNew && <input name="name" placeholder="Full name" required minLength={2} className="field" />}
          <input name="email" type="email" placeholder="Email" required className="field" />
          <input name="password" type="password" placeholder="Password (8+ characters)" required minLength={8} className="field" />
          {error && <p role="alert" className="text-sm text-red-700">{error}</p>}
          <button className="btn w-full" disabled={busy}>{isNew ? 'Create account' : 'Log in'}</button>
          <button type="button" className="cursor-pointer text-sm text-brand underline" onClick={() => { setIsNew(!isNew); setError('') }}>
            {isNew ? 'I already have an account' : 'New student? Register'}
          </button>
        </form>
      </section>
    </main>
  )
}
