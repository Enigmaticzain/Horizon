# ADR 0003 — Local-first identity and authorization

- Status: accepted
- Date: 2026-12-29

## Context

Private engineering files require server-side isolation and a simple local deployment.

## Decision

Use hashed passwords and signed, expiring bearer JWTs. Resolve project roles on every
protected request. Return 404 for private projects to outsiders. Keep authentication
rate limiting (120 API requests/minute and 20 authentication attempts/minute) in memory
for the initial single-process deployment.

## Consequences

- No email verification, OAuth provider, refresh-token rotation, or distributed rate
  limiter is active yet.
- A multi-worker or internet-facing deployment requires Redis/shared rate limiting,
  HTTPS, secret rotation, and a reviewed session strategy.
