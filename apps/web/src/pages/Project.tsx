import { FormEvent, useCallback, useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import FilePreview from '../components/FilePreview'
import { api, fetchBlob, formatBytes, formatDate } from '../lib/api'
import type { Project, ProjectFile, User } from '../lib/types'

type Tab = 'overview' | 'files' | 'revisions' | 'discussion' | 'team'
interface ActivityItem { id: string; action: string; detail: string; created_at: string; user?: User | null }

export default function ProjectPage({ user }: { user: User | null }) {
  const { id = '' } = useParams()
  const navigate = useNavigate()
  const [project, setProject] = useState<Project | null>(null)
  const [selectedId, setSelectedId] = useState<string | null>(null)
  const [tab, setTab] = useState<Tab>('overview')
  const [activity, setActivity] = useState<ActivityItem[]>([])
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [busy, setBusy] = useState(false)
  const [uploadPath, setUploadPath] = useState('/')
  const [uploadFile, setUploadFile] = useState<File | null>(null)
  const [revisionMessage, setRevisionMessage] = useState('')
  const [commentBody, setCommentBody] = useState('')
  const [proposalTitle, setProposalTitle] = useState('')
  const [proposalDescription, setProposalDescription] = useState('')
  const [variationName, setVariationName] = useState('')
  const [variationDescription, setVariationDescription] = useState('')
  const [collaboratorUsername, setCollaboratorUsername] = useState('')
  const [collaboratorRole, setCollaboratorRole] = useState('viewer')
  const [reportOpen, setReportOpen] = useState(false)
  const [reportReason, setReportReason] = useState('')
  const [settingsVisibility, setSettingsVisibility] = useState<'public' | 'private'>('private')
  const [settingsArchived, setSettingsArchived] = useState(false)
  const [settingsDescription, setSettingsDescription] = useState('')

  const load = useCallback(async () => {
    if (!id) return
    setError('')
    try {
      const data = await api<Project>(`/api/projects/${id}`)
      setProject(data)
      setSelectedId(current => current && data.files?.some(file => file.id === current) ? current : data.files?.[0]?.id || null)
      setSettingsVisibility(data.visibility)
      setSettingsArchived(data.archived)
      setSettingsDescription(data.description)
      api<ActivityItem[]>(`/api/projects/${id}/activity`).then(setActivity).catch(() => setActivity([]))
    } catch (err) { setError(err instanceof Error ? err.message : 'Could not load project') }
  }, [id])

  useEffect(() => { load() }, [load])

  const files = project?.files || []
  const selectedFile = files.find(file => file.id === selectedId) || files[0]
  const canEdit = project?.current_user_role === 'owner' || project?.current_user_role === 'editor'
  const isOwner = project?.current_user_role === 'owner'

  const fail = (err: unknown) => setError(err instanceof Error ? err.message : 'The request could not be completed')
  const succeed = (message: string) => { setNotice(message); setError('') }
  const download = async (file: ProjectFile) => {
    try {
      const blob = await fetchBlob(`/api/projects/${id}/files/${file.id}/download`)
      const url = URL.createObjectURL(blob)
      const anchor = document.createElement('a'); anchor.href = url; anchor.download = file.asset.filename; anchor.click()
      window.setTimeout(() => URL.revokeObjectURL(url), 1000)
    } catch (err) { fail(err) }
  }
  const upload = async (event: FormEvent) => {
    event.preventDefault()
    if (!uploadFile) { setError('Choose a file to upload.'); return }
    setBusy(true); setError('')
    const body = new FormData(); body.append('file', uploadFile); body.append('path', uploadPath)
    try {
      await api(`/api/projects/${id}/files`, { method: 'POST', body })
      setUploadFile(null); setRevisionMessage(''); succeed('Native asset uploaded and revision snapshot created.')
      await load()
    } catch (err) { fail(err) } finally { setBusy(false) }
  }
  const createRevision = async (event: FormEvent) => {
    event.preventDefault(); setBusy(true)
    try { await api(`/api/projects/${id}/revisions`, { method: 'POST', body: JSON.stringify({ message: revisionMessage }) }); setRevisionMessage(''); succeed('Revision snapshot created.'); await load() }
    catch (err) { fail(err) } finally { setBusy(false) }
  }
  const restore = async (revisionId: string) => {
    setBusy(true)
    try { await api(`/api/projects/${id}/revisions/${revisionId}/restore`, { method: 'POST' }); succeed('Revision restored as a new snapshot.'); await load() }
    catch (err) { fail(err) } finally { setBusy(false) }
  }
  const addComment = async (event: FormEvent) => {
    event.preventDefault(); setBusy(true)
    try { await api(`/api/projects/${id}/comments`, { method: 'POST', body: JSON.stringify({ body: commentBody }) }); setCommentBody(''); succeed('Comment added to the project record.'); await load() }
    catch (err) { fail(err) } finally { setBusy(false) }
  }
  const createProposal = async (event: FormEvent) => {
    event.preventDefault(); setBusy(true)
    try { await api(`/api/projects/${id}/proposals`, { method: 'POST', body: JSON.stringify({ title: proposalTitle, description: proposalDescription }) }); setProposalTitle(''); setProposalDescription(''); succeed('Design change proposal opened.'); await load() }
    catch (err) { fail(err) } finally { setBusy(false) }
  }
  const updateProposal = async (proposalId: string, status: string) => {
    try { await api(`/api/projects/${id}/proposals/${proposalId}`, { method: 'PATCH', body: JSON.stringify({ status }) }); succeed(`Proposal marked ${status}.`); await load() }
    catch (err) { fail(err) }
  }
  const createVariation = async (event: FormEvent) => {
    event.preventDefault(); setBusy(true)
    try { await api(`/api/projects/${id}/variations`, { method: 'POST', body: JSON.stringify({ name: variationName, description: variationDescription, revision_id: project?.revisions?.[0]?.id || null }) }); setVariationName(''); setVariationDescription(''); succeed('Design variation recorded.'); await load() }
    catch (err) { fail(err) } finally { setBusy(false) }
  }
  const addCollaborator = async (event: FormEvent) => {
    event.preventDefault(); setBusy(true)
    try { await api(`/api/projects/${id}/collaborators`, { method: 'POST', body: JSON.stringify({ username: collaboratorUsername, role: collaboratorRole }) }); setCollaboratorUsername(''); succeed('Collaborator added.'); await load() }
    catch (err) { fail(err) } finally { setBusy(false) }
  }
  const removeCollaborator = async (userId: string) => {
    try { await api(`/api/projects/${id}/collaborators/${userId}`, { method: 'DELETE' }); succeed('Collaborator removed.'); await load() }
    catch (err) { fail(err) }
  }
  const duplicate = async () => {
    setBusy(true)
    try { const copy = await api<Project>(`/api/projects/${id}/duplicate`, { method: 'POST' }); navigate(`/project/${copy.id}`) }
    catch (err) { fail(err) } finally { setBusy(false) }
  }
  const report = async (event: FormEvent) => {
    event.preventDefault(); setBusy(true)
    try { await api('/api/reports', { method: 'POST', body: JSON.stringify({ project_id: id, reason: reportReason }) }); setReportOpen(false); setReportReason(''); succeed('Report submitted for review.') }
    catch (err) { fail(err) } finally { setBusy(false) }
  }
  const saveSettings = async (event: FormEvent) => {
    event.preventDefault(); setBusy(true)
    try { await api(`/api/projects/${id}`, { method: 'PATCH', body: JSON.stringify({ visibility: settingsVisibility, archived: settingsArchived, description: settingsDescription }) }); succeed('Project settings saved.'); await load() }
    catch (err) { fail(err) } finally { setBusy(false) }
  }

  if (error && !project) return <div className="page"><div className="notice notice-error"><h2>Project unavailable</h2><p>{error}</p><Link className="button" to="/">Return to project index</Link></div></div>
  if (!project) return <div className="page"><div className="loading-state"><span className="loading-line" />Loading engineering record…</div></div>

  return <div className="page project-page">
    <div className="breadcrumb"><Link to="/">Project index</Link><span>/</span><span>{project.category}</span><span>/</span><strong>{project.slug}</strong></div>
    <section className="project-heading"><div><div className="eyebrow"><span>PROJECT RECORD</span> {project.visibility.toUpperCase()} · {project.category.toUpperCase()}</div><h1>{project.name}</h1><p>{project.description || 'No description has been added to this project.'}</p></div><div className="project-actions"><button className="button" onClick={duplicate} disabled={busy}>Duplicate</button><button className="button" onClick={() => setReportOpen(true)}>Report</button>{canEdit && <button className="button button-accent" onClick={() => setTab('revisions')}>Create revision</button>}</div></section>
    <div className="project-meta-bar"><span>OWNER <strong>@{project.owner?.username || 'unknown'}</strong></span><span>LICENSE <strong>{project.license}</strong></span><span>UPDATED <strong>{formatDate(project.updated_at)}</strong></span><span>ASSETS <strong>{files.length}</strong></span>{project.archived && <span className="archived-label">ARCHIVED</span>}</div>
    {notice && <div className="notice notice-success">{notice}<button className="text-button" onClick={() => setNotice('')}>Dismiss</button></div>}
    {error && <div className="notice notice-error">{error}<button className="text-button" onClick={() => setError('')}>Dismiss</button></div>}
    <nav className="workspace-tabs" aria-label="Project sections">{([['overview', 'Overview'], ['files', `Files ${files.length ? `(${files.length})` : ''}`], ['revisions', 'Revisions'], ['discussion', 'Discussion & changes'], ['team', 'Team']] as Array<[Tab, string]>).map(([key, label]) => <button key={key} className={tab === key ? 'active' : ''} onClick={() => setTab(key)}>{label}</button>)}</nav>

    {tab === 'overview' && <div className="overview-layout">
      <div className="overview-main"><section className="panel"><div className="panel-heading"><span className="eyebrow">SYSTEM DEFINITION</span><h2>Project manifest</h2></div><pre className="manifest-viewer">{JSON.stringify(project.manifest, null, 2)}</pre><div className="tag-row">{project.tags.map(tag => <span className="tag" key={tag}>{tag}</span>)}</div></section>
        <section className="panel"><div className="panel-heading"><span className="eyebrow">AUDIT TRAIL</span><h2>Recent activity</h2></div>{activity.length ? <div className="activity-list">{activity.slice(0, 8).map(item => <div className="activity-item" key={item.id}><span className="activity-marker" /><div><strong>{item.action.replaceAll('_', ' ')}</strong><p>{item.detail || 'Project event recorded'}</p></div><time>{formatDate(item.created_at)}</time></div>)}</div> : <p className="muted-copy">No activity has been recorded for this project yet.</p>}</section>
      </div>
      <aside className="overview-side"><section className="panel"><div className="panel-heading"><span className="eyebrow">ACCESS & PRESERVATION</span><h2>Project controls</h2></div>{canEdit ? <form onSubmit={saveSettings} className="settings-form"><label>Description<textarea rows={4} value={settingsDescription} onChange={e => setSettingsDescription(e.target.value)} /></label><label>Visibility<select value={settingsVisibility} onChange={e => setSettingsVisibility(e.target.value as 'public' | 'private')}><option value="private">Private — authorized collaborators</option><option value="public">Public — read access</option></select></label><label className="checkbox-label"><input type="checkbox" checked={settingsArchived} onChange={e => setSettingsArchived(e.target.checked)} /> Archive this project</label><button className="button button-accent button-full" disabled={busy}>Save project settings</button></form> : <div className="access-note"><strong>{project.current_user_role === 'public' ? 'Public read access' : 'Authorized access'}</strong><p>Only owners and editors can change project settings or upload assets. Licensing remains attached to the project record.</p></div>}</section>
        <section className="panel"><span className="eyebrow">RECENT REVISIONS</span>{project.revisions?.slice(0, 4).map(revision => <button className="revision-link" key={revision.id} onClick={() => setTab('revisions')}><span>{formatDate(revision.created_at)}</span><strong>{revision.message}</strong></button>)}</section>
      </aside>
    </div>}

    {tab === 'files' && <div className="files-workspace"><div className="files-layout"><aside className="panel file-tree"><div className="panel-heading"><span className="eyebrow">DIRECTORY / COMPONENTS</span><h2>Project files</h2></div>{files.length ? files.map(file => <button key={file.id} className={`file-tree-item ${selectedFile?.id === file.id ? 'selected' : ''}`} onClick={() => setSelectedId(file.id)}><span className="file-icon">{file.asset.filename.split('.').pop()?.toUpperCase() || 'FILE'}</span><span><strong>{file.path}</strong><small>{formatBytes(file.asset.size)} · {file.asset.mime}</small></span></button>) : <p className="muted-copy">No files yet. Upload the first native engineering asset.</p>}</aside>
      <div>{selectedFile ? <FilePreview file={selectedFile} projectId={id} onDownload={() => download(selectedFile)} /> : <div className="empty-state"><span>◇</span><h3>Select a native asset</h3><p>Upload a model or document to begin exploring this project.</p></div>}</div></div>
      {canEdit && <form className="panel upload-panel" onSubmit={upload}><div className="panel-heading"><span className="eyebrow">CONTENT-ADDRESSED INGEST</span><h2>Upload engineering asset</h2></div><div className="form-grid"><label>Destination directory<input value={uploadPath} onChange={e => setUploadPath(e.target.value)} placeholder="/models or /documentation" /></label><label>Native file<input type="file" required onChange={e => setUploadFile(e.target.files?.[0] || null)} /></label></div><div className="upload-note">Size and type are validated on the server. Uploading creates an immutable revision snapshot; the original bytes are retained.</div><button className="button button-accent" disabled={busy || !uploadFile}>{busy ? 'Uploading…' : 'Upload & create revision'}</button></form>}
    </div>}

    {tab === 'revisions' && <div className="revisions-layout"><section className="panel"><div className="panel-heading"><span className="eyebrow">IMMUTABLE SNAPSHOTS</span><h2>Revision history</h2></div>{canEdit && <form className="inline-form" onSubmit={createRevision}><input required value={revisionMessage} onChange={e => setRevisionMessage(e.target.value)} placeholder="Describe the engineering change…" /><button className="button button-accent" disabled={busy}>Snapshot current state</button></form>}<div className="revision-list">{project.revisions?.map(revision => <article className="revision-item" key={revision.id}><div className="revision-number">{String((project.revisions?.length || 0) - (project.revisions?.findIndex(item => item.id === revision.id) || 0)).padStart(2, '0')}</div><div><div className="revision-title"><h3>{revision.message}</h3><span>{formatDate(revision.created_at)}</span></div><p>by @{revision.author?.username || 'unknown'} · {(revision.snapshot.files || []).length} assets in snapshot {revision.parent_id && <span>· parent {revision.parent_id.slice(0, 8)}</span>}</p>{canEdit && <button className="text-button" onClick={() => restore(revision.id)} disabled={busy}>Restore this revision</button>}</div></article>)}</div></section>
      <aside className="panel"><span className="eyebrow">VERSIONING MODEL</span><h2>Native-first history</h2><p className="muted-copy">Each snapshot references content-addressed assets. Binary CAD files are not treated as mergeable text; geometry-aware comparison is a planned milestone.</p><div className="schema-note">MANIFEST SCHEMA<br /><strong>{String(project.manifest?.schema_version || '1.0')}</strong></div></aside>
    </div>}

    {tab === 'discussion' && <div className="discussion-layout"><section className="panel"><div className="panel-heading"><span className="eyebrow">DISCUSSION</span><h2>Project comments</h2></div>{user ? <form className="inline-form comment-form" onSubmit={addComment}><textarea required rows={3} value={commentBody} onChange={e => setCommentBody(e.target.value)} placeholder="Add a technical observation or question…" /><button className="button button-accent">Post comment</button></form> : <p className="muted-copy"><Link to="/login">Sign in</Link> to join the technical discussion.</p>}
        <div className="comment-list">{project.comments?.map(comment => <article className="comment-item" key={comment.id}><div className="comment-author"><span className="avatar avatar-small">{comment.author?.display_name?.slice(0, 1).toUpperCase() || '?'}</span><strong>@{comment.author?.username || 'unknown'}</strong><time>{formatDate(comment.created_at)}</time></div><p>{comment.body}</p></article>)}{!project.comments?.length && <p className="muted-copy">No comments yet. Start the engineering conversation.</p>}</div>
      </section>
      <aside className="panel changes-panel"><div className="panel-heading"><span className="eyebrow">CONTROLLED CHANGE</span><h2>Design proposals</h2></div>
        {canEdit && <form className="stack-form" onSubmit={createProposal}><input required value={proposalTitle} onChange={e => setProposalTitle(e.target.value)} placeholder="Proposal title" /><textarea rows={3} value={proposalDescription} onChange={e => setProposalDescription(e.target.value)} placeholder="What changes, and why?" /><button className="button button-accent">Open proposal</button></form>}
        <div className="proposal-list">{project.proposals?.map(proposal => <article className="proposal-item" key={proposal.id}><div className="proposal-status">{proposal.status.toUpperCase()}</div><h3>{proposal.title}</h3><p>{proposal.description}</p><small>by @{proposal.author?.username || 'unknown'} · {formatDate(proposal.created_at)}</small>{canEdit && <div className="proposal-actions"><button className="text-button" onClick={() => updateProposal(proposal.id, 'approved')}>Approve</button><button className="text-button" onClick={() => updateProposal(proposal.id, 'rejected')}>Reject</button><button className="text-button" onClick={() => updateProposal(proposal.id, 'open')}>Reopen</button></div>}</article>)}{!project.proposals?.length && <p className="muted-copy">No change proposals have been opened.</p>}</div>
        <div className="variation-block"><span className="eyebrow">DESIGN VARIATIONS</span><h3>Record an alternative</h3>{canEdit && <form className="stack-form" onSubmit={createVariation}><input required value={variationName} onChange={e => setVariationName(e.target.value)} placeholder="Variation name" /><textarea rows={2} value={variationDescription} onChange={e => setVariationDescription(e.target.value)} placeholder="Relationship to the latest revision" /><button className="button">Save variation</button></form>}<div>{project.variations?.map(variation => <div className="variation-item" key={variation.id}><strong>{variation.name}</strong><p>{variation.description}</p><small>{formatDate(variation.created_at)}</small></div>)}</div></div>
      </aside>
    </div>}
    {tab === 'team' && <div className="team-layout"><section className="panel"><div className="panel-heading"><span className="eyebrow">ROLE-BASED ACCESS</span><h2>Project team</h2></div><div className="team-list"><div className="team-item"><span className="avatar">{project.owner?.display_name?.slice(0, 1).toUpperCase() || 'O'}</span><div><strong>@{project.owner?.username || 'unknown'}</strong><p>Project owner · full control</p></div><span className="role-label">OWNER</span></div>{project.collaborators?.map(member => <div className="team-item" key={member.id}><span className="avatar">{member.display_name?.slice(0, 1).toUpperCase() || member.username[0].toUpperCase()}</span><div><strong>@{member.username}</strong><p>{member.bio || 'Project collaborator'}</p></div><span className="role-label">{member.project_role.toUpperCase()}</span>{isOwner && <button className="text-button danger" onClick={() => removeCollaborator(member.id)}>Remove</button>}</div>)}</div>
      {isOwner && <form className="inline-form team-form" onSubmit={addCollaborator}><input required value={collaboratorUsername} onChange={e => setCollaboratorUsername(e.target.value)} placeholder="Username" /><select value={collaboratorRole} onChange={e => setCollaboratorRole(e.target.value)}><option value="viewer">Viewer</option><option value="editor">Editor</option></select><button className="button button-accent">Add collaborator</button></form>}
      {!isOwner && <p className="muted-copy">Only the project owner can manage collaborators. Organization roles are resolved by the API.</p>}
    </section><aside className="panel"><span className="eyebrow">PERMISSION MODEL</span><h2>Least privilege</h2><p className="muted-copy">Viewers can read and discuss. Editors can upload, restore, and propose changes. Owners manage the team and project settings.</p><div className="schema-note">PRIVATE PROJECTS<br /><strong>404 TO OUTSIDERS</strong></div></aside></div>}

    {reportOpen && <div className="modal-backdrop" role="presentation" onMouseDown={event => { if (event.target === event.currentTarget) setReportOpen(false) }}><form className="modal modal-small" onSubmit={report}><div className="modal-heading"><div><span className="eyebrow">CONTENT REVIEW</span><h2>Report this project</h2></div><button type="button" className="icon-button" onClick={() => setReportOpen(false)} aria-label="Close">×</button></div><p className="muted-copy">Report abusive, infringing, or unsafe content. Reports are stored for review and do not expose private files.</p><label>Reason<textarea required rows={5} value={reportReason} onChange={e => setReportReason(e.target.value)} placeholder="Describe the concern and any relevant evidence…" /></label><div className="modal-actions"><button type="button" className="button" onClick={() => setReportOpen(false)}>Cancel</button><button className="button button-accent" disabled={busy}>Submit report</button></div></form></div>}
  </div>
}
