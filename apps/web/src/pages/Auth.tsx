import { FormEvent, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { api, setToken } from '../lib/api'
import type { User } from '../lib/types'

export default function Auth({ onAuthenticated }: { onAuthenticated: (user: User, token: string) => void }) {
  const navigate = useNavigate()
  const [mode, setMode] = useState<'login' | 'register'>('login')
  const [form, setForm] = useState({ email: '', username: '', password: '', display_name: '' })
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const submit = async (event: FormEvent) => {
    event.preventDefault(); setBusy(true); setError('')
    try {
      const result = mode === 'login'
        ? await api<{ token: string; user: User }>('/api/auth/login', { method: 'POST', body: JSON.stringify({ username: form.username, password: form.password }) })
        : await api<{ token: string; user: User }>('/api/auth/register', { method: 'POST', body: JSON.stringify(form) })
      setToken(result.token)
      onAuthenticated(result.user, result.token)
      navigate('/workspace')
    } catch (err) { setError(err instanceof Error ? err.message : 'Authentication failed') }
    finally { setBusy(false) }
  }

  return <div className="page auth-page">
    <section className="auth-context"><div className="eyebrow"><span>IDENTITY</span> SECURE ENGINEERING WORKSPACE</div><h1>One record.<br /><em>Every revision.</em></h1><p>Authenticate to create private projects, collaborate with a team, and keep native engineering assets under your control.</p><div className="auth-principles"><div><span>01</span><strong>Server-side authorization</strong><p>Private project isolation is enforced by the API.</p></div><div><span>02</span><strong>Content-addressed assets</strong><p>SHA-256 storage reduces duplicate engineering data.</p></div><div><span>03</span><strong>Native files preserved</strong><p>Previews never replace the original upload.</p></div></div></section>
    <section className="auth-panel"><div className="auth-tabs"><button className={mode === 'login' ? 'active' : ''} onClick={() => { setMode('login'); setError('') }}>Sign in</button><button className={mode === 'register' ? 'active' : ''} onClick={() => { setMode('register'); setError('') }}>Create account</button></div>
      <form onSubmit={submit} className="auth-form"><div><span className="eyebrow">{mode === 'login' ? 'WELCOME BACK' : 'JOIN HORIZON'}</span><h2>{mode === 'login' ? 'Enter your workspace' : 'Create your identity'}</h2></div>
        {mode === 'register' && <><label>Email address<input required type="email" autoComplete="email" value={form.email} onChange={e => setForm({ ...form, email: e.target.value })} placeholder="you@institution.edu" /></label><label>Username<input required minLength={3} value={form.username} onChange={e => setForm({ ...form, username: e.target.value })} placeholder="engineering_username" /></label><label>Display name<input value={form.display_name} onChange={e => setForm({ ...form, display_name: e.target.value })} placeholder="Your name or team" /></label></>}
        {mode === 'login' && <label>Username or email<input required autoComplete="username" value={form.username} onChange={e => setForm({ ...form, username: e.target.value })} placeholder="username or email" /></label>}
        <label>Password<input required minLength={8} type="password" autoComplete={mode === 'login' ? 'current-password' : 'new-password'} value={form.password} onChange={e => setForm({ ...form, password: e.target.value })} placeholder="At least 8 characters" /></label>
        {error && <div className="notice notice-error">{error}</div>}
        <button className="button button-accent button-full" disabled={busy}>{busy ? 'Authenticating…' : mode === 'login' ? 'Sign in to Horizon' : 'Create account'}</button>
        <p className="form-note">Passwords are hashed. Sessions use signed, expiring tokens. Do not reuse a password from another service.</p>
      </form>
      <Link to="/" className="back-link">← Return to project index</Link>
    </section>
  </div>
}
