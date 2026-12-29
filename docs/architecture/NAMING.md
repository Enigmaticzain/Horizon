# Naming and coding conventions

- Product name: **HORIZON — by SZM**; working name, not trademark-cleared.
- API routes: `/api/<resource>`; JSON errors use FastAPI's `detail` field.
- IDs are UUID strings. Project slugs are lowercase letters, numbers, `_`, and `-`.
- Project paths are normalized POSIX-style paths beginning with `/`; never use `..`.
- Python: type hints, SQLAlchemy models in `models.py`, routers in `routers/`.
- TypeScript: strict mode, functional components, relative API URLs, no raw HTML injection.
- Assets: content hash in storage; original native filename/path in project records.
- Documentation: ADRs for significant decisions; status labels distinguish implemented,
  partial, and planned capabilities.
- Security: no secrets in Git, no private asset URLs, no execution of uploaded files.
