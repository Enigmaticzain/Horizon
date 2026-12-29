# Validation record

Executed in the workspace on 2026-12-29. Results below are actual command results, not
pre-filled acceptance claims.

## Automated checks

- `cd apps/api && ../../.venv/bin/python -m pytest -q` — **5 passed**. Covers authentication,
  profiles, private metadata/asset isolation, upload/download, deduplication, revisions,
  collaborators, proposals, variations, follows, organizations, reports, and validation.
- `cd apps/web && npm run build` — **passed** (TypeScript + Vite production build).
- `cd apps/web && npm audit --audit-level=high` — **0 vulnerabilities** after updating
  React Router to 7.18.8.
- `.venv/bin/pip-audit -r apps/api/requirements.txt` — **no known vulnerabilities** after
  replacing python-jose/passlib with PyJWT + direct bcrypt and updating affected pins.
- `python3 -m compileall -q apps/api/app apps/api/tests` — **passed**.
- Secret pattern scan over source files (excluding dependencies/caches) — **no findings**.
- Live API and Vite processes were started on `0.0.0.0:8000` and `0.0.0.0:5173`; `/health`
  and the `/api/health` proxy returned 200. Seeded demo login returned a token.

## Manual acceptance checklist

- [x] Real sample project created by the local seed and visible through the API.
- [x] Sample STL uploaded and retrieved byte-for-byte in the integration test.
- [x] Private project and private asset return 404 to unauthenticated outsiders.
- [x] Revision history and collaboration APIs exercised by automated tests.
- [x] Frontend production build and responsive CSS rules compile.
- [x] Browser-driven desktop/mobile smoke using a temporary Playwright/Chromium runtime:
  login, project creation, STL upload, revision creation, 3D canvas rendering, commenting,
  and a 390px viewport all passed with no browser console errors and no horizontal overflow.
- [x] API restart persistence check: the browser-created project, asset, revisions, and
  comment remained available after stopping and restarting the API.
- [x] Secret scan and Python/npm dependency audits completed with no findings.

## Known limitations

Browser previews do not execute uploaded code. CAD conversion, geometry comparison,
remote storage, and advanced simulation remain planned. See `docs/roadmap/STATUS.md`.
