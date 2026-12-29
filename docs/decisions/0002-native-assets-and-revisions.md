# ADR 0002 — Native assets and content-addressed revisions

- Status: accepted
- Date: 2026-12-29

## Context

Engineering information must survive conversion, and binary CAD files cannot safely be
merged as ordinary text.

## Decision

Preserve original bytes. Store assets by SHA-256, reference them from normalized project
paths, and store immutable revision snapshots of manifest and asset references. Previews
are derived representations only. A restore creates a new snapshot.

## Consequences

- Identical uploads deduplicate without losing project-specific filenames or paths.
- Private assets are available only through authorized project download routes.
- Geometry-aware diff, assembly dependency graphs, and format-aware conflict resolution
  remain planned. No claim is made that ordinary Git merging can combine binary CAD.
