# Engineering viewer boundary

The initial interactive viewer lives in `apps/web/src/components/Viewer.tsx` and uses
Three.js `STLLoader`, `OBJLoader`, and `GLTFLoader` with orbit controls.

## Supported now

- STL, OBJ, GLB, and glTF browser previews.
- Text/Markdown/JSON/YAML/CSV/XML/source document viewing.
- PDF embedding where the browser supports it, plus native download.
- Other native formats remain preserved and downloadable without a fake preview.

## Security and isolation boundary

A preview is fetched from the project-scoped download endpoint with the user's token.
There is no public `/assets/{sha256}` route. Private projects return 404 to unauthorized
callers. Uploaded files are data only: the API does not execute scripts or run CAD
conversion. Resource-intensive conversion and geometry comparison must move to a
separately sandboxed worker with CPU, memory, time, and network limits before enablement.

## Future adapters

STEP/IGES, native CAD, PCB, and drawing renderers should be implemented behind this
boundary. A renderer must never silently replace or delete the original upload.
