export interface User {
  id: string
  username: string
  email?: string
  display_name: string
  bio: string
  role: string
  created_at: string
  storage_used_bytes?: number
  storage_quota_bytes?: number
  follower_count?: number
  following_count?: number
  is_following?: boolean
  projects?: Project[]
}

export interface Project {
  id: string
  name: string
  slug: string
  description: string
  category: string
  tags: string[]
  visibility: 'public' | 'private'
  license: string
  archived: boolean
  org_id?: string | null
  owner_id: string
  owner?: User | null
  manifest: Record<string, unknown>
  file_count?: number | null
  created_at: string
  updated_at: string
  files?: ProjectFile[]
  revisions?: Revision[]
  collaborators?: Array<User & { project_role: string }>
  proposals?: Proposal[]
  comments?: Comment[]
  variations?: DesignVariation[]
  current_user_role?: string | null
}

export interface Asset {
  id: string
  sha256: string
  filename: string
  mime: string
  size: number
  created_at: string
}

export interface ProjectFile {
  id: string
  path: string
  asset: Asset
  revision_id?: string | null
  uploaded_by: string
  created_at: string
}

export interface Revision {
  id: string
  project_id: string
  author?: User | null
  message: string
  parent_id?: string | null
  snapshot: { manifest?: Record<string, unknown>; files?: Array<Record<string, unknown>> }
  created_at: string
}

export interface Comment {
  id: string
  project_id: string
  body: string
  file_id?: string | null
  author?: User | null
  created_at: string
}

export interface Proposal {
  id: string
  title: string
  description: string
  status: string
  author?: User | null
  created_at: string
}

export interface DesignVariation {
  id: string
  project_id: string
  name: string
  description: string
  revision_id?: string | null
  created_at: string
}

export interface Organization {
  id: string
  name: string
  slug: string
  description: string
  owner_id: string
  created_at: string
  members?: Array<User & { membership_role: string }>
  projects?: Project[]
}
