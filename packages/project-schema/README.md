# Horizon project manifest — schema 1.0

`schema.json` is the initial versioned contract for project metadata. It deliberately
allows extension fields so mechanical, electrical, research, and software projects can
share a record without forcing one domain's model onto every other domain.

## Rules

- The manifest describes relationships and metadata; it never replaces native files.
- `components[].native_file` refers to a project path, not a public asset URL.
- Dependencies use component IDs. Assembly graphs and geometry-aware comparison are
  planned consumers of this schema, not claims of current support.
- Additive fields require a minor schema version. Breaking changes require a new major
  version and a migration record in `docs/decisions/`.
- Validate manifests before accepting them in future API versions. The current local
  API stores the initial manifest as JSON and exposes it in revision snapshots.

Example:

```json
{
  "schema_version": "1.0",
  "name": "Optical mount",
  "units": "mm",
  "components": [
    {"id": "base", "name": "Mount base", "type": "part", "native_file": "/models/base.stl", "material": "Aluminum 6061"}
  ]
}
```
