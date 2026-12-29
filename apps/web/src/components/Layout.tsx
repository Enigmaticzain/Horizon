import { NavLink, Link, useNavigate } from 'react-router-dom'
import type { ReactNode } from 'react'
import type { User } from '../lib/types'
import { api, setToken } from '../lib/api'

interface Props {
  children: ReactNode
  user: User | null
  onUserChange: (user: User | null) => void
}

export default function Layout({ children, user, onUserChange }: Props) {
  const navigate = useNavigate()
  const logout = async () => {
    try { await api('/api/auth/logout', { method: 'POST' }) } catch { /* Local logout still works if the network is unavailable. */ }
    setToken(null)
    onUserChange(null)
    navigate('/')
  }
  return <div className="app-shell">
    <header className="topbar">
      <Link to="/" className="brand" aria-label="Horizon home">
        <span className="brand-mark">H<span>／</span></span>
        <span><strong>HORIZON</strong><small>by SZM</small></span>
      </Link>
      <nav className="main-nav" aria-label="Main navigation">
        <NavLink to="/" end>Explore</NavLink>
        <NavLink to="/workspace">Workspace</NavLink>
        <NavLink to="/organizations">Organizations</NavLink>
        <a href="/api/docs" target="_blank" rel="noreferrer">API <span className="external-arrow">↗</span></a>
      </nav>
      <div className="account-area">
        <span className="core-label"><i /> ENGINEERING CORE</span>
        {user ? <div className="account-menu">
          <Link to={`/profile/${user.username}`} className="avatar" title="Your profile">{user.display_name?.slice(0, 1).toUpperCase() || user.username[0].toUpperCase()}</Link>
          <div className="account-copy"><strong>{user.display_name || user.username}</strong><span>@{user.username}</span></div>
          <button className="text-button" onClick={logout}>Sign out</button>
        </div> : <Link className="button button-small button-accent" to="/login">Sign in <span>↗</span></Link>}
      </div>
    </header>
    <main>{children}</main>
    <footer className="footer">
      <div><span className="footer-brand">HORIZON</span><span>Engineering knowledge, preserved & connected.</span></div>
      <div><span>IMAGINE FURTHER. BUILD THE FUTURE.</span><span>Independent of SZM Forge · Local-first foundation</span></div>
    </footer>
  </div>
}
