# Horizon architecture overview

## Decision: modular monolith

Horizon starts as one deployable API and one web application. The boundaries are
intentional: authentication, projects, assets, visualization, versioning, permissions,
and integrations can evolve without turning the initial local deployment into a fleet
of microservices.

```text
React / TypeScript web
  │  relative /api requests (Vite proxy in development, nginx in Docker)
  ▼
FastAPI modular monolith
  ├─ auth + profiles + organizations + RBAC
  ├─ project metadata + discovery + activity
  ├─ content-addressed asset storage + authorized downloads
  ├─ revision snapshots + proposals + variations + comments
  └─ integration adapters (future; no SZM dependency)
  │
  ├─ SQL database (SQLite locally; PostgreSQL-compatible DATABASE_URL)
  └─ local content-addressed files (S3-compatible adapter is future work)
```

## Module map

| Module | Responsibility | Current boundary |
| --- | --- | --- |
| `apps/api/app/auth.py` | Password hashing, signed JWTs, current-user resolution | Bearer tokens; no cookie session dependency |
| `apps/api/app/permissions.py` | Project role resolution and private-project 404 behavior | Owner / editor / viewer / organization roles |
| `apps/api/app/routers/` | HTTP use cases and validation | OpenAPI at `/docs` |
| `apps/api/app/storage.py` | SHA-256 content-addressed local files | No public hash-based download route |
| `apps/api/app/models.py` | Relational records and revision snapshots | SQLAlchemy; JSON manifest fields |
| `apps/web/src/components/Viewer.tsx` | Browser geometry rendering | Three.js; native bytes remain authoritative |
| `packages/project-schema/` | Versioned manifest contract | Schema 1.0; extensions allowed |
| `packages/integrations/` | Future remote adapter contract | No mandatory SZM Forge or Zero dependency |

## Authorization model

A project owner has full control. Collaborators receive editor or viewer roles.
Organization owners/admins can create organization projects; organization membership
roles are mapped to project roles by the API. Public projects grant read access only.
Private project metadata and file downloads return 404 to outsiders. Every download is
project-scoped; there is no unauthenticated content-addressed asset endpoint.

## Revision and asset model

An upload is hashed with SHA-256 and stored once. A project file row points to the
content hash and a normalized project path. Each upload creates an immutable revision
snapshot containing the manifest and references to the current assets. Restoring a
snapshot creates a new revision rather than rewriting history. Binary CAD files are
never treated as text-mergeable.

## Storage and operating economics

The local backend provides deduplication, per-user quotas, size limits, and persistent
files under `storage/` (or the configured volume). It does not yet provide S3 lifecycle
policies, resumable uploads, backups, or usage monitoring. Those are explicit upcoming
milestones, not active cloud commitments.

## Security posture

Passwords are hashed; JWTs expire; authorization is server-side; upload extensions and
sizes are checked; paths reject traversal; scripts are stored but never executed;
security headers, a general 120 requests/minute API limiter, and stricter authentication
rate limiting are enabled for a single local process. Uploaded geometry and
documents are untrusted. Future conversion/preview workers must be sandboxed with
resource limits. The development secret must be replaced before any shared deployment.
