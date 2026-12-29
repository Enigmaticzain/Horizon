# HORIZON — Agent Instructions

Read this file first. Horizon is an engineering collaboration platform by SZM.

## Navigation
- `apps/api/` — FastAPI backend (auth, projects, storage, versioning, permissions)
- `apps/web/` — React + TypeScript frontend (Vite, Three.js viewer)
- `packages/project-schema/` — versioned engineering manifest JSON Schema
- `packages/engineering-viewer/` — viewer integration and security boundary
- `packages/integrations/` — future remote adapter contract; no mandatory SZM dependency
- `infrastructure/` — Docker Compose, Dockerfiles, and nginx proxy
- `docs/` — architecture, research, ADRs, roadmap, development and validation guides
- `apps/api/tests/` — executable API acceptance tests

## Commands
```bash
# Backend (from repository root)
python3 -m venv .venv
.venv/bin/pip install -r apps/api/requirements.txt
cd apps/api && ../../.venv/bin/uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
# Frontend (separate terminal, from repository root)
cd apps/web && npm ci && npm run dev -- --port 5173
# Tests and audits
cd apps/api && ../../.venv/bin/python -m pytest -q
../../.venv/bin/pip-audit -r requirements.txt
cd ../web && npm run build && npm audit --audit-level=high
# Seed demo data (from repository root)
cd apps/api && ../../.venv/bin/python -m app.seed
# Full stack (Docker)
docker compose -f infrastructure/docker-compose.yml up --build
```

## Rules
- Modular monolith; keep module boundaries (auth/projects/storage/viewer/versioning).
- Never commit secrets, `.env`, databases, `storage/`, `node_modules/`, or `dist/`.
- All uploaded files are untrusted: validate size/type, content-address by SHA-256, never execute.
- Private projects must never leak via public APIs, previews, search, or logs.
- Binary CAD files are never text-merged; use format-aware comparison (future).
- Public visibility ≠ copying/commercial/AI-training rights; preserve license + attribution.
- Keep `main` primary; do not force-push or bypass reviews.
- Document ADRs for significant decisions in `docs/decisions/`.
- Distinguish implemented vs planned in docs; never fabricate test results.
- Run backend tests, frontend build, and dependency audits before integration.

## Status (see docs/roadmap/STATUS.md)
Implemented: auth, profiles, orgs, projects CRUD, content-addressed upload/download,
revisions, comments, collaborators, follows, reports, search/explore, activity, 3D preview
(STL/OBJ/GLB/self-contained glTF), document viewer, local persistence, and Docker/CI files.
Partial: external-resource glTF, lifecycle storage, distributed rate limiting, and broader
browser/device coverage. Planned: geometry diff, assembly graphs, simulation, digital twins,
SZM AI/Forge integration, S3/lifecycle operations, and marketplaces.
