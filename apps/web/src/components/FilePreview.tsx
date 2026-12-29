import { Suspense, lazy, useEffect, useState } from 'react'
import { fetchBlob, formatBytes } from '../lib/api'
import type { ProjectFile } from '../lib/types'

const Viewer = lazy(() => import('./Viewer'))

const textExtensions = new Set(['.md', '.txt', '.json', '.yaml', '.yml', '.csv', '.xml', '.py', '.c', '.h', '.cpp', '.ino', '.hex'])
const modelExtensions = new Set(['.stl', '.obj', '.glb', '.gltf'])

interface Props { file: ProjectFile; projectId: string; onDownload: () => void }

export default function FilePreview({ file, projectId, onDownload }: Props) {
  const extension = file.asset.filename.includes('.') ? `.${file.asset.filename.split('.').pop()?.toLowerCase()}` : ''
  const isModel = modelExtensions.has(extension)
  const isText = textExtensions.has(extension)
  const isPdf = extension === '.pdf'
  const [url, setUrl] = useState('')
  const [text, setText] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    let cancelled = false
    let objectUrl = ''
    setUrl(''); setText(''); setError('')
    if (!isModel && !isText && !isPdf) return
    fetchBlob(`/api/projects/${projectId}/files/${file.id}/download?inline=true`).then(async blob => {
      objectUrl = URL.createObjectURL(blob)
      if (cancelled) { URL.revokeObjectURL(objectUrl); return }
      setUrl(objectUrl)
      if (isText) setText(await blob.text())
    }).catch(err => { if (!cancelled) setError(err instanceof Error ? err.message : 'Could not load preview') })
    return () => { cancelled = true; if (objectUrl) URL.revokeObjectURL(objectUrl) }
  }, [file.id, projectId, isModel, isText, isPdf])

  return <div className="file-preview">
    <div className="file-preview-header"><div><span className="eyebrow">NATIVE ASSET / {extension || 'FILE'}</span><h3>{file.asset.filename}</h3></div><button className="button button-small" onClick={onDownload}>Download native file</button></div>
    <div className="asset-meta"><span>{file.path}</span><span>{formatBytes(file.asset.size)}</span><span>SHA-256 {file.asset.sha256.slice(0, 12)}…</span></div>
    {error ? <div className="notice notice-error"><strong>Preview unavailable</strong><p>{error}</p><button className="text-button" onClick={onDownload}>Download native file instead</button></div> :
      isModel && url ? <Suspense fallback={<div className="loading-state">Loading 3D engine…</div>}><Viewer url={url} extension={extension} filename={file.asset.filename} /></Suspense> :
      isText ? <pre className="document-viewer">{text || 'Loading document…'}</pre> :
      isPdf && url ? <object className="pdf-viewer" data={url} type="application/pdf"><p>PDF preview is unavailable. <a href={url} target="_blank" rel="noreferrer">Open the document</a>.</p></object> :
      !isModel && !isText && !isPdf ? <div className="native-file-state"><span className="native-file-icon">{extension || 'FILE'}</span><h3>Native engineering asset</h3><p>No interactive preview is registered for {extension || 'this format'}. The original file is preserved and ready to download.</p><button className="button" onClick={onDownload}>Download {file.asset.filename}</button></div> :
      <div className="loading-state"><span className="loading-line" />Preparing authorized preview…</div>}
  </div>
}
