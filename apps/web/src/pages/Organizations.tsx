import { FormEvent, useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../lib/api'
import type { Organization, User } from '../lib/types'

export default function Organizations({ user }: { user: User | null }) {
  const [organizations, setOrganizations] = useState<Organization[]>([])
  const [selected, setSelected] = useState<Organization | null>(null)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [creating, setCreating] = useState(false)
  const [showCreate, setShowCreate] = useState(false)
  const [form, setForm] = useState({ name: '', slug: '', description: '' })
  const [memberName, setMemberName] = useState('')

  const load = useCallback(async () => {
    try { setOrganizations(await api<Organization[]>('/api/organizations')) } catch (err) { setError(err instanceof Error ? err.message : 'Could not load organizations') }
  }, [])
  useEffect(() => { load() }, [load])
  const open = async (slug: string) => {
    try { setSelected(await api<Organization>(`/api/organizations/${slug}`)); setError('') } catch (err) { setError(err instanceof Error ? err.message : 'Could not load organization') }
  }
  const create = async (event: FormEvent) => {
    event.preventDefault(); setCreating(true); setError('')
    try { const org = await api<Organization>('/api/organizations', { method: 'POST', body: JSON.stringify(form) }); setForm({ name: '', slug: '', description: '' }); await load(); await open(org.slug); setNotice('Organization workspace created.') }
    catch (err) { setError(err instanceof Error ? err.message : 'Could not create organization') } finally { setCreating(false) }
  }
  const addMember = async (event: FormEvent) => {
    event.preventDefault(); if (!selected) return
    try { await api(`/api/organizations/${selected.slug}/members?username=${encodeURIComponent(memberName)}&role=member`, { method: 'POST' }); setMemberName(''); setNotice('Organization member added.'); await open(selected.slug) }
    catch (err) { setError(err instanceof Error ? err.message : 'Could not add member') }
  }
  const canManage = !!selected && !!user && selected.members?.some(member => member.username === user.username && ['owner', 'admin'].includes(member.membership_role))
  return <div className="page organizations-page"><div className="breadcrumb"><Link to="/">Horizon</Link><span>/</span><strong>Organizations</strong></div><section className="explore-intro"><div><div className="eyebrow"><span>03</span> SHARED ENGINEERING WORKSPACES</div><h1>Teams, with<br /><em>clear ownership.</em></h1><p className="intro-copy">Organizations provide a shared boundary for project ownership, membership roles, and collaborative engineering records.</p></div><div className="intro-index"><span>WORKSPACES</span><strong>{String(organizations.length).padStart(2, '0')}</strong><small>REGISTERED</small></div></section>
    {error && <div className="notice notice-error">{error}</div>}{notice && <div className="notice notice-success">{notice}</div>}
    <div className="organizations-layout"><section><div className="section-heading"><div><span className="eyebrow">DIRECTORY</span><h2>Organization workspaces</h2></div>{user ? <button className="button button-accent" onClick={() => setShowCreate(!showCreate)}>{showCreate ? 'Close form' : '+ New organization'}</button> : <Link className="button" to="/login">Sign in to create</Link>}</div><div className="org-list">{organizations.map(org => <button key={org.id} className={`org-card ${selected?.id === org.id ? 'selected' : ''}`} onClick={() => open(org.slug)}><span className="org-mark">{org.name.slice(0, 1)}</span><span><strong>{org.name}</strong><small>@{org.slug} · View workspace</small></span><span>↗</span></button>)}{!organizations.length && <div className="empty-state"><h3>No organizations registered</h3><p>Create the first shared engineering workspace.</p></div>}</div></section>
      <aside className="panel org-detail">{selected ? <><div className="panel-heading"><span className="eyebrow">WORKSPACE / @{selected.slug}</span><h2>{selected.name}</h2></div><p>{selected.description || 'No organization description provided.'}</p><h3>Members</h3><div className="member-list">{selected.members?.map(member => <div key={member.id}><strong>@{member.username}</strong><span>{member.membership_role}</span></div>)}</div><h3>Projects</h3><div className="org-projects">{selected.projects?.map(project => <Link key={project.id} to={`/project/${project.id}`}>{project.name}<span>↗</span></Link>)}{!selected.projects?.length && <p className="muted-copy">No visible projects in this workspace.</p>}</div>{canManage && <form className="stack-form" onSubmit={addMember}><label>Add member by username<input required value={memberName} onChange={e => setMemberName(e.target.value)} placeholder="username" /></label><button className="button">Add member</button></form>}</> : <div className="empty-state"><span>◎</span><h3>Select a workspace</h3><p>Organization membership and project visibility are resolved by the API.</p></div>}</aside>
    </div>
    {user && showCreate && <form className="panel org-create-form" onSubmit={create}><div className="panel-heading"><span className="eyebrow">NEW WORKSPACE</span><h2>Create an organization</h2></div><div className="form-grid"><label>Organization name<input required value={form.name} onChange={e => setForm({ ...form, name: e.target.value })} placeholder="Engineering team" /></label><label>URL slug<input required value={form.slug} onChange={e => setForm({ ...form, slug: e.target.value.toLowerCase().replace(/[^a-z0-9_-]/g, '-') })} placeholder="engineering-team" /></label></div><label>Description<textarea rows={3} value={form.description} onChange={e => setForm({ ...form, description: e.target.value })} /></label><button className="button button-accent" disabled={creating}>{creating ? 'Creating…' : 'Create workspace'}</button></form>}
  </div>
}
