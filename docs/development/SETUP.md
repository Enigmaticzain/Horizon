# Local development

## Prerequisites

- Python 3.11+
- Node.js 22+ and npm
- Optional: Docker with Compose for the containerized workflow

No paid cloud account is required. SQLite and local file storage are the defaults.

## Backend

```bash
python3 -m venv .venv
.venv/bin/pip install -r apps/api/requirements.txt
cd apps/api
../../.venv/bin/uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API listens on port 8000. OpenAPI is at `http://localhost:8000/docs`; health is
`http://localhost:8000/health`.

## Frontend

In a second terminal:

```bash
cd apps/web
npm ci
npm run dev -- --port 5173
```

Open `http://localhost:5173`. The browser uses relative `/api` URLs; Vite proxies them
to the API. The dev server binds `0.0.0.0` and permits preview hosts.

## Demo data and tests

```bash
cd apps/api
../../.venv/bin/python -m app.seed
../../.venv/bin/python -m pytest -q
cd ../web
npm run build
npm audit --audit-level=high
```

Demo login after seeding: `horizon_demo` / `horizon-demo`. The seed is local demonstration
data, not a production account. Delete the local database/storage directory to reset it.

## Configuration

Copy `.env.example` to `apps/api/.env` or set environment variables. Important settings:
`DATABASE_URL`, `SECRET_KEY`, `STORAGE_DIR`, `MAX_UPLOAD_MB`, and `CORS_ORIGINS`.
Replace the development secret before any shared deployment. Never commit `.env`.

## Docker

```bash
export SECRET_KEY='replace-with-a-long-random-local-secret'
docker compose -f infrastructure/docker-compose.yml up --build
```

The web container serves the production build and proxies `/api/` to the API container.
The named `horizon_data` volume persists SQLite and uploaded assets across restarts.

## Reset / persistence check

Stop the API, restart the same command without deleting `horizon.db` or `storage/`, and
verify that login and project downloads still work. Do not delete the volume when testing
persistence.
