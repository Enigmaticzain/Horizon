import { useEffect, useState } from 'react'
import { Link, Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import Explore from './pages/Explore'
import ProjectPage from './pages/Project'
import Auth from './pages/Auth'
import Profile from './pages/Profile'
import Organizations from './pages/Organizations'
import { api, getToken, setToken } from './lib/api'
import type { User } from './lib/types'

export default function App() {
  const [user, setUser] = useState<User | null>(null)
  useEffect(() => {
    if (!getToken()) return
    api<User>('/api/auth/me').then(setUser).catch(() => setToken(null))
  }, [])
  return <Layout user={user} onUserChange={setUser}>
    <Routes>
      <Route path="/" element={<Explore user={user} />} />
      <Route path="/workspace" element={<Explore user={user} workspace />} />
      <Route path="/project/:id" element={<ProjectPage user={user} />} />
      <Route path="/login" element={<Auth onAuthenticated={setUser} />} />
      <Route path="/profile/:username" element={<Profile user={user} onUserChange={setUser} />} />
      <Route path="/organizations" element={<Organizations user={user} />} />
      <Route path="*" element={<div className="page"><div className="empty-state"><span>404</span><h1>Record not found</h1><p>The requested Horizon route does not exist.</p><Link className="button button-accent" to="/">Return to project index</Link></div></div>} />
    </Routes>
  </Layout>
}
