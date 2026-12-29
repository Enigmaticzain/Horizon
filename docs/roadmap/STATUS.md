# Horizon implementation status

Last updated: 2026-12-29. This is a capability inventory, not a claim of production readiness.

## Implemented and exercised

- Account registration/login, hashed passwords, expiring JWTs, profiles and portfolios.
- Individual and organization workspaces with organization roles.
- Project create/edit/archive, public/private visibility, categories, tags, manifests,
  search/discovery, and license-preserving duplication rules.
- Server-side project authorization and private-project isolation.
- Native file upload/download, extension/size validation, normalized paths, SHA-256
  content addressing, deduplication, and per-user storage quotas.
- Immutable revision snapshots, upload-created history, revision restore, design
  variations, change proposals, comments, collaborators, follows, reports, and activity.
- Interactive STL/OBJ/GLB/self-contained glTF previews, text/document viewing, PDF
  embedding where supported, and authorized native downloads.
- Local SQLite persistence, Docker Compose files, OpenAPI docs, and CI workflow.

## Partially implemented

- glTF with external `.bin`/texture resources may require packaging as GLB or a future
  resource-aware loader.
- Storage quotas are per-user accounting for newly stored assets; there is no lifecycle
  garbage collection or organization-level quota yet.
- Rate limiting is in-memory and intended for a single local API process.
- Responsive layouts are implemented in CSS and passed a browser-driven 390px smoke check;
  continued visual review across additional devices remains good practice.

## Planned, not active

- Geometry-aware revision comparison, assembly dependency graphs, and engineering-aware
  conflict resolution.
- STEP/IGES/native CAD conversion and isolated geometry preview workers.
- Simulation configuration execution, digital twin versioning, and reproducible results.
- SZM Forge/Zero/SZM AI integrations; none are mandatory or activated.
- S3-compatible storage, resumable uploads, lifecycle management, backup/restore, and
  storage/bandwidth monitoring.
- Organization following, reusable-component discovery, curated showcases, and full
  historical project duplication (current duplication copies the working state).
- Marketplaces, enterprise PDM, local-first sync, and offline collaboration.
- Email verification, production session hardening, distributed rate limiting, and
  automated security scanning in CI beyond dependency audit.

## Repository and licensing

The repository is public. Do not commit secrets, private engineering data, proprietary
SZM components, or internal security details. The working name is not trademark-cleared.
No irreversible public licensing policy has been selected; project-level license metadata
is preserved and duplication of all-rights-reserved/proprietary public projects is denied.
