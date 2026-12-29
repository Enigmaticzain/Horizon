# Integration adapters

SZM Forge, Zero, external CAD tools, cloud object storage, and optional computation are
behind explicit adapter boundaries. They are not required for the local application.

The current integration contract is intentionally small:

1. Authenticate with a user-scoped credential; never put secrets in project manifests.
2. Exchange project IDs and content hashes, not private file bytes, with a remote service.
3. Preserve the native asset and record the conversion provenance.
4. Enforce the same project authorization before requesting a remote preview.
5. Fail closed when an integration is unavailable; local engineering work remains usable.

No SZM Forge or Zero installation is mandatory. Future adapters require owner approval,
a license/security review, and an ADR before activation.

## Public architecture observation (2026-12-29)

The public [SZM Forge repository](https://github.com/Enigmaticzain/szm_forge) describes
a C++20 native geometry/assembly/simulation surface, a React desktop interface, and
Python CAD/AI services. Horizon should treat those as optional local computation
capabilities behind an authenticated adapter, exchanging project IDs and content hashes
rather than copying source or requiring a Forge installation. Its public README also
states that the prototype is not production certification; Horizon must independently
validate every integrated workflow. No Forge code or agent instructions are imported
into this repository.
