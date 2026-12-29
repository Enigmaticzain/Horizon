# External research and component notes

Research reviewed on 2026-12-29. These sources informed architecture only; Horizon does
not copy their interfaces, branding, or proprietary implementation. Licenses below refer
to the source/component, not to Horizon project content.

| Source | Purpose | License / terms | Integration benefit | Technical limitations | Security implications |
| --- | --- | --- | --- | --- | --- |
| [three.js](https://github.com/mrdoob/three.js) and [MIT license](https://github.com/mrdoob/three.js/blob/dev/LICENSE) | Browser geometry rendering | MIT | STL/OBJ/glTF loaders and orbit controls accelerate the initial viewer | WebGL is not a CAD kernel; complex/native formats need adapters | Treat models as untrusted; isolate heavy parsing and rendering |
| [FastAPI](https://github.com/fastapi/fastapi) | API framework and OpenAPI | MIT | Typed validation, dependency injection, documented interfaces | Does not provide authorization or storage policy by itself | Server-side permission checks and upload limits remain Horizon responsibilities |
| [React](https://github.com/facebook/react) | Web interface | MIT | Maintainable component architecture | Bundle size and browser compatibility need management | Escape content by default; avoid raw HTML for uploaded documents |
| [Khronos glTF 2.0 specification](https://github.com/KhronosGroup/glTF/blob/main/specification/2.0/Specification.adoc) and [repository licensing](https://github.com/KhronosGroup/glTF/blob/main/CONTRIBUTING.adoc) | Interoperable 3D asset representation | Specification text CC BY 4.0; other repository files Apache-2.0/MIT as marked | GLB/self-contained glTF previews and future interchange | glTF is a transmission format, not a native CAD authoring format; external resources need packaging | Parser/resource exhaustion requires limits and isolated processing |
| [FreeCAD](https://github.com/FreeCAD/FreeCAD) | Future native CAD interoperability reference | LGPL-2.0-or-later | Potential future import/export adapter | No FreeCAD code is integrated now; conversion is resource-intensive | Run conversion in a sandbox; preserve original bytes and provenance |
| [GrabCAD](https://en.wikipedia.org/wiki/GrabCAD) | Existing engineering collaboration/community reference | Proprietary platform; Wikipedia text is separately licensed | Identified discovery, sharing, and collaboration workflows to study | Proprietary service and interface; no code or branding reused | Do not expose private files through public preview URLs or third-party services |
| [Git](https://github.com/git/git) | Conceptual revision-control reference | GPL-2.0-only | Informed immutable history and contributor attribution | Text merging is unsafe for binary CAD | Use format-aware comparison before any merge feature |

## Reuse decision

Use properly licensed open-source components where they improve reliability: FastAPI,
React, Three.js, SQLAlchemy, and Vite. Preserve their package notices through dependencies.
No proprietary SZM Forge component or private integration is included in this public
repository. External standards are referenced for future interoperability, not silently
converted or discarded.
