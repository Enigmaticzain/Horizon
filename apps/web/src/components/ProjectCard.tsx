import { Link } from 'react-router-dom'
import type { Project } from '../lib/types'
import { formatDate } from '../lib/api'

export default function ProjectCard({ project }: { project: Project }) {
  return <Link to={`/project/${project.id}`} className="project-card">
    <div className="project-card-top"><span className="category-label">{project.category}</span><span className={`visibility ${project.visibility}`}>{project.visibility === 'public' ? 'PUBLIC' : 'PRIVATE'}</span></div>
    <h3>{project.name}</h3>
    <p>{project.description || 'No project description provided.'}</p>
    <div className="tag-row">{project.tags.slice(0, 3).map(tag => <span className="tag" key={tag}>{tag}</span>)}{project.tags.length === 0 && <span className="tag tag-muted">uncategorized</span>}</div>
    <div className="project-card-bottom"><span>@{project.owner?.username || 'unknown'}</span><span>{project.file_count || 0} assets</span><span>{formatDate(project.updated_at)}</span></div>
  </Link>
}
