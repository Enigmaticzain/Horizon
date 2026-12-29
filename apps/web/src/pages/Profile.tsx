import { FormEvent, useCallback, useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import ProjectCard from '../components/ProjectCard'
import { api } from '../lib/api'
import type { User } from '../lib/types'

export default function Profile({ user, onUserChange }: { user: User | null; onUserChange: (user: User) => void }) {
  const { username = '' } = useParams()
  const [profile, setProfile] = useState<User | null>(null)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [editing, setEditing] = useState(false)
  const [form, setForm] = useState({ display_name: '', bio: '' })
  const own = user?.username === username

  const load = useCallback(async () => {
    try {
      const data = await api<User>(`/api/users/${username}`)
      setProfile(data); setForm({ display_name: data.display_name, bio: data.bio })
    } catch (err) { setError(err instanceof Error ? err.message : 'Could not load profile') }
  }, [username])
  useEffect(() => { load() }, [load])

  const toggleFollow = async () => {
    try { await api(`/api/users/${username}/follow`, { method: profile?.is_following ? 'DELETE' : 'POST' }); setNotice(profile?.is_following ? 'Unfollowed.' : 'Followed.'); await load() }
    catch (err) { setError(err instanceof Error ? err.message : 'Could not update follow relationship') }
  }
  const save = async (event: FormEvent) => {
    event.preventDefault()
    try { const updated = await api<User>('/api/users/me', { method: 'PUT', body: JSON.stringify(form) }); setProfile({ ...profile!, ...updated }); onUserChange(updated); setEditing(false); setNotice('Profile saved.'); await load() }
    catch (err) { setError(err instanceof Error ? err.message : 'Could not save profile') }
  }
  if (error && !profile) return <div className="page"><div className="notice notice-error">{error}<Link to="/">Back to index</Link></div></div>
  if (!profile) return <div className="page"><div className="loading-state">Loading engineer profile…</div></div>
  return <div className="page profile-page"><div className="breadcrumb"><Link to="/">Project index</Link><span>/</span><strong>@{profile.username}</strong></div>
    <section className="profile-heading"><div className="profile-identity"><span className="avatar avatar-large">{profile.display_name?.slice(0, 1).toUpperCase() || profile.username[0].toUpperCase()}</span><div><div className="eyebrow">ENGINEER PROFILE / PORTFOLIO</div><h1>{profile.display_name || profile.username}</h1><p>@{profile.username} · joined {new Date(profile.created_at).toLocaleDateString()}</p></div></div><div className="profile-actions">{own ? <button className="button" onClick={() => setEditing(!editing)}>{editing ? 'Cancel editing' : 'Edit profile'}</button> : user ? <button className="button button-accent" onClick={toggleFollow}>{profile.is_following ? 'Unfollow' : 'Follow'} @{profile.username}</button> : <Link className="button button-accent" to="/login">Sign in to follow</Link>}</div></section>
    {notice && <div className="notice notice-success">{notice}</div>}{error && <div className="notice notice-error">{error}</div>}
    <div className="profile-layout"><section className="panel"><div className="panel-heading"><span className="eyebrow">PROFILE RECORD</span><h2>About this engineer</h2></div>{editing && own ? <form className="stack-form" onSubmit={save}><label>Display name<input value={form.display_name} onChange={e => setForm({ ...form, display_name: e.target.value })} /></label><label>Bio<textarea rows={5} value={form.bio} onChange={e => setForm({ ...form, bio: e.target.value })} /></label><button className="button button-accent">Save profile</button></form> : <><p className="profile-bio">{profile.bio || 'No biography has been added yet.'}</p><div className="profile-numbers"><div><strong>{profile.follower_count || 0}</strong><span>FOLLOWERS</span></div><div><strong>{profile.following_count || 0}</strong><span>FOLLOWING</span></div><div><strong>{profile.projects?.length || 0}</strong><span>VISIBLE PROJECTS</span></div></div>{own && <div className="storage-note">LOCAL STORAGE <strong>{profile.storage_used_bytes || 0} / {profile.storage_quota_bytes || 0} bytes</strong></div>}</>}</section>
      <aside className="panel"><span className="eyebrow">ATTRIBUTION</span><h2>Engineering identity</h2><p className="muted-copy">Project ownership and contributor attribution are preserved with each revision. Public profiles do not expose email addresses or storage usage.</p></aside></div>
    <section className="profile-projects"><div className="section-heading"><div><span className="eyebrow">PORTFOLIO</span><h2>Projects by @{profile.username}</h2></div></div>{profile.projects?.length ? <div className="project-grid">{profile.projects.map(project => <ProjectCard project={project} key={project.id} />)}</div> : <div className="empty-state"><h3>No visible projects</h3><p>This engineer has not published a project in this index.</p></div>}</section>
  </div>
}
