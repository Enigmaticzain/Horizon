import { FormEvent, useCallback, useEffect, useMemo, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import ProjectCard from '../components/ProjectCard'
import { api, formatBytes } from '../lib/api'
import type { Organization, Project, User } from '../lib/types'

const categories = ['mechanical', 'electrical', 'electronics', 'robotics', 'aerospace', 'automotive', 'civil', 'manufacturing', 'physics', 'simulation', 'software']

export default function Explore({ user, workspace = false }: { user: User | null; workspace?: boolean }) {
  const navigate = useNavigate()
  const [projects, setProjects] = useState<Project[]>([])
  const [query, setQuery] = useState('')
  const [category, setCategory] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [showCreate, setShowCreate] = useState(false)
  const [organizations, setOrganizations] = useState<Organization[]>([])
  const [saving, setSaving] = useState(false)
  const [form, setForm] = useState({ name: '', description: '', category: 'mechanical', visibility: 'private', license: 'All rights reserved', tags: '', org_id: '' })

  const load = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      const params = new URLSearchParams()
      if (query) params.set('q', query)
      if (category) params.set('category', category)
      const data = await api<Project[]>(`/api/projects?${params.toString()}`)
      setProjects(workspace && user ? data.filter(project => project.owner_id === user.id) : data)
    } catch (err) { setError(err instanceof Error ? err.message : 'Could not load projects') }
    finally { setLoading(false) }
  }, [query, category, workspace, user])

  useEffect(() => {
    const timer = window.setTimeout(load, 180)
    return () => window.clearTimeout(timer)
  }, [load])

  useEffect(() => { if (showCreate && user) api<Organization[]>('/api/organizations').then(setOrganizations).catch(() => undefined) }, [showCreate, user])

  const stats = useMemo(() => ({
    projects: projects.length,
    assets: projects.reduce((sum, project) => sum + (project.file_count || 0), 0),
    categories: new Set(projects.map(project => project.category)).size,
  }), [projects])

  const openCreate = () => {
    if (!user) { navigate('/login'); return }
    setShowCreate(true)
  }
  const createProject = async (event: FormEvent) => {
    event.preventDefault()
    setSaving(true); setError('')
    try {
      const project = await api<Project>('/api/projects', { method: 'POST', body: JSON.stringify({
        name: form.name, description: form.description, category: form.category, visibility: form.visibility,
        license: form.license, tags: form.tags.split(',').map(tag => tag.trim()).filter(Boolean),
        org_id: form.org_id || null, manifest: { schema_version: '1.0', units: 'mm', components: [] },
      }) })
      setShowCreate(false)
      navigate(`/project/${project.id}`)
    } catch (err) { setError(err instanceof Error ? err.message : 'Could not create project') }
    finally { setSaving(false) }
  }

  if (workspace && !user) return <div className="page"><div className="empty-state"><span>01</span><h1>Your workspace is private</h1><p>Sign in to see projects owned by you and continue engineering work.</p><Link className="button button-accent" to="/login">Sign in to workspace</Link></div></div>

  return <div className="page explore-page">
    <section className="explore-intro">
      <div>
        <div className="eyebrow"><span>01</span> ENGINEERING COLLABORATION / PRESERVATION</div>
        <h1>{workspace ? 'Your engineering workspace.' : <>Keep the system.<br /><em>Advance the design.</em></>}</h1>
        <p className="intro-copy">{workspace ? 'Projects, native assets, revisions, and conversations in one working environment.' : 'A working environment for complete engineering projects — from native CAD and electronics to research, firmware, and validation evidence.'}</p>
      </div>
      <div className="intro-index"><span>HORIZON / INDEX</span><strong>{String(stats.projects).padStart(2, '0')}</strong><small>VISIBLE PROJECTS</small></div>
    </section>

    <section className="index-stats" aria-label="Project index statistics">
      <div><span>PROJECTS</span><strong>{String(stats.projects).padStart(2, '0')}</strong></div>
      <div><span>INDEXED ASSETS</span><strong>{String(stats.assets).padStart(2, '0')}</strong></div>
      <div><span>DISCIPLINES</span><strong>{String(stats.categories).padStart(2, '0')}</strong></div>
      <div className="storage-stat"><span>YOUR LOCAL STORAGE</span><strong>{user ? formatBytes(user.storage_used_bytes) : '—'}</strong><small>{user ? `of ${formatBytes(user.storage_quota_bytes)} quota` : 'Sign in to track usage'}</small></div>
    </section>

    <section className="project-index">
      <div className="section-heading"><div><span className="eyebrow">PROJECT INDEX</span><h2>{workspace ? 'Owned by you' : 'Explore engineering systems'}</h2></div><button className="button button-accent" onClick={openCreate}>+ New project</button></div>
      <div className="filter-bar">
        <form onSubmit={event => { event.preventDefault(); load() }} className="search-field"><span>⌕</span><input value={query} onChange={event => setQuery(event.target.value)} placeholder="Search projects, descriptions, categories…" aria-label="Search projects" /><button type="submit">Search</button></form>
        <select value={category} onChange={event => setCategory(event.target.value)} aria-label="Filter by discipline"><option value="">All disciplines</option>{categories.map(item => <option key={item} value={item}>{item[0].toUpperCase() + item.slice(1)}</option>)}</select>
      </div>
      {error && <div className="notice notice-error">{error}</div>}
      {loading ? <div className="loading-state"><span className="loading-line" />Loading project index…</div> : projects.length === 0 ? <div className="empty-state"><span>∅</span><h3>No projects in this index</h3><p>Create a project or change your search filters to continue.</p><button className="button" onClick={openCreate}>Create a project</button></div> : <div className="project-grid">{projects.map(project => <ProjectCard project={project} key={project.id} />)}</div>}
    </section>

    {showCreate && <div className="modal-backdrop" role="presentation" onMouseDown={event => { if (event.target === event.currentTarget) setShowCreate(false) }}>
      <form className="modal" onSubmit={createProject}>
        <div className="modal-heading"><div><span className="eyebrow">NEW ENGINEERING PROJECT</span><h2>Establish a project record</h2></div><button type="button" className="icon-button" onClick={() => setShowCreate(false)} aria-label="Close">×</button></div>
        <label>Project name<input required value={form.name} onChange={e => setForm({ ...form, name: e.target.value })} placeholder="e.g. Thermal control assembly" /></label>
        <label>Description<textarea value={form.description} onChange={e => setForm({ ...form, description: e.target.value })} placeholder="Scope, requirements, and current state" rows={3} /></label>
        <div className="form-grid"><label>Discipline<select value={form.category} onChange={e => setForm({ ...form, category: e.target.value })}>{categories.map(item => <option key={item} value={item}>{item}</option>)}</select></label><label>Visibility<select value={form.visibility} onChange={e => setForm({ ...form, visibility: e.target.value })}><option value="private">Private</option><option value="public">Public</option></select></label></div>
        <div className="form-grid"><label>License<input value={form.license} onChange={e => setForm({ ...form, license: e.target.value })} /></label><label>Tags <span className="label-hint">comma separated</span><input value={form.tags} onChange={e => setForm({ ...form, tags: e.target.value })} placeholder="optics, prototype" /></label></div>
        {organizations.length > 0 && <label>Organization workspace<select value={form.org_id} onChange={e => setForm({ ...form, org_id: e.target.value })}><option value="">Individual workspace</option>{organizations.map(org => <option key={org.id} value={org.id}>{org.name}</option>)}</select></label>}
        <p className="form-note">Native files remain the source of truth. Public visibility does not grant commercial or AI-training rights.</p>
        <div className="modal-actions"><button type="button" className="button" onClick={() => setShowCreate(false)}>Cancel</button><button className="button button-accent" disabled={saving}>{saving ? 'Creating…' : 'Create project'}</button></div>
      </form>
    </div>}
  </div>
}
