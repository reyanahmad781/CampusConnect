import { useEffect, useState } from 'react'
import { api } from './api'
import AuthPage from './components/AuthPage'
import Dashboard from './components/Dashboard'

export default function App() {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(!!localStorage.getItem('token'))

  useEffect(() => {
    if (!loading) return
    api('/auth/me')
      .then(setUser)
      .catch((e) => e.status === 401 && localStorage.removeItem('token'))
      .finally(() => setLoading(false))
  }, [])

  const login = ({ token, user }) => { localStorage.setItem('token', token); setUser(user) }
  const logout = () => { localStorage.removeItem('token'); setUser(null) }

  if (loading) return <p className="p-8">Loading…</p>
  return user ? <Dashboard user={user} onLogout={logout} /> : <AuthPage onLogin={login} />
}
