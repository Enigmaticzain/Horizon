# ADR 0001 — Start with a modular monolith

- Status: accepted
- Date: 2026-12-29

## Context

Horizon must support many engineering disciplines without making SZM Forge or Zero a
prerequisite. The initial team needs a reliable local workflow, not premature distributed
infrastructure.

## Decision

Use FastAPI + SQLAlchemy as one modular API, React + TypeScript + Vite as the web client,
and Three.js behind a viewer boundary. Use SQLite for zero-configuration local persistence
and keep `DATABASE_URL` ready for PostgreSQL. Use a content-addressed local filesystem
adapter behind the storage module.

## Consequences

- Local startup needs no paid service and persists across API restarts.
- Module interfaces remain clear for future S3, worker, and integration adapters.
- Horizontal scaling, resumable uploads, and isolated conversion workers are not yet
  implemented; they require separate ADRs before activation.
