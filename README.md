# HORIZON — by SZM

**Imagine Further. Build the Future.**

Horizon is an independent platform for creating, preserving, managing, discovering,
reviewing, sharing and collaboratively improving complete engineering projects —
mechanical, electrical, electronics, robotics, aerospace, automotive, civil,
manufacturing, physics, simulation, digital twins, and associated software.

> Working name — not legally trademark-cleared. Horizon is independent of SZM Forge
> and Zero; no SZM product is required to use it.

## Quick start (local, no paid services)

### Terminal 1 — API
```bash
python3 -m venv .venv
.venv/bin/pip install -r apps/api/requirements.txt
cd apps/api
../../.venv/bin/uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Terminal 2 — web
```bash
cd apps/web
npm ci
npm run dev -- --port 5173   # http://localhost:5173
```

Optional local demo data (from the repository root):
```bash
cd apps/api && ../../.venv/bin/python -m app.seed
# Demo login: horizon_demo / horizon-demo
```

API docs: http://localhost:8000/docs · Health: http://localhost:8000/health

Docker: `docker compose -f infrastructure/docker-compose.yml up --build`

## Features (implemented)
- Secure password hashing, expiring JWT auth, profiles, portfolios, organizations, RBAC
- Projects: create/edit/archive, public/private, categories/tags, search/explore
- Content-addressed file storage (SHA-256 dedup), upload/download, quotas
- Revisions, design variations, change proposals, comments, collaborators, activity
- Interactive 3D previews (STL/OBJ/GLB/self-contained glTF) + document viewer
- Follows, reports, audit logs, local rate limiting, upload validation

See `docs/roadmap/STATUS.md` for implemented vs planned capabilities,
`docs/development/SETUP.md` for exact commands, and `docs/development/VALIDATION.md`
for executed checks and remaining validation items. Architecture and external source
notes are in `docs/architecture/`; agent instructions are in `AGENTS.md`.

License: no irreversible public licensing policy has been selected; project-level
license metadata is preserved and owner approval is required for repository policy changes.
