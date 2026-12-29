import re
from pathlib import PurePosixPath
from fastapi import HTTPException, UploadFile

MAX_UPLOAD_BYTES = 100 * 1024 * 1024
# Extensions are allowlisted; scripts are stored as data and are never executed.
ALLOWED_EXTENSIONS = {
    ".stl", ".obj", ".glb", ".gltf", ".3mf", ".step", ".stp", ".iges", ".igs",
    ".dxf", ".dwg", ".sldprt", ".sldasm", ".ipt", ".iam", ".fcstd", ".catpart",
    ".catproduct", ".kicad_pcb", ".kicad_sch", ".sch", ".pcb", ".brd", ".gbr",
    ".json", ".yaml", ".yml", ".md", ".txt", ".pdf", ".csv", ".xml", ".svg",
    ".zip", ".py", ".c", ".h", ".cpp", ".ino", ".hex", ".bin", ".jsonschema",
}
DANGEROUS_EXTENSIONS = {".exe", ".dll", ".so", ".dylib", ".bat", ".cmd", ".msi", ".scr"}
MIME_BY_EXTENSION = {
    ".stl": "model/stl", ".obj": "text/plain", ".glb": "model/gltf-binary",
    ".gltf": "model/gltf+json", ".step": "application/step", ".stp": "application/step",
    ".dxf": "image/vnd.dxf", ".pdf": "application/pdf", ".json": "application/json",
    ".md": "text/markdown", ".txt": "text/plain", ".csv": "text/csv", ".svg": "image/svg+xml",
    ".yaml": "text/plain", ".yml": "text/plain", ".xml": "application/xml", ".jsonschema": "application/json",
    ".py": "text/x-python", ".c": "text/x-c", ".cpp": "text/x-c++", ".ino": "text/x-c++",
    ".hex": "text/plain", ".bin": "application/octet-stream", ".zip": "application/zip",
}
SAFE_INLINE_MIME = {
    "application/json", "application/pdf", "model/stl", "model/gltf+json", "model/gltf-binary",
}

def normalize_relative_path(value: str) -> str:
    value = (value or "/").replace("\\", "/").strip()
    if "\x00" in value:
        raise HTTPException(400, "Invalid file path")
    path = PurePosixPath(value)
    if path.is_absolute():
        path = PurePosixPath(*path.parts[1:])
    if any(part in {"", ".", ".."} for part in path.parts):
        raise HTTPException(400, "File paths cannot contain traversal segments")
    normalized = str(path)
    if normalized in {"", "."}:
        normalized = "/"
    return normalized

def validate_filename(filename: str) -> str:
    name = (filename or "asset").replace("\\", "/").split("/")[-1].strip()
    name = re.sub(r"[^A-Za-z0-9_.() +\[\]-]", "_", name)[:240] or "asset"
    suffix = "." + name.rsplit(".", 1)[-1].lower() if "." in name else ""
    if suffix in DANGEROUS_EXTENSIONS:
        raise HTTPException(415, "Executable file types are not accepted")
    if suffix and suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(415, f"Unsupported engineering file type: {suffix}")
    return name

def extension_of(filename: str) -> str:
    return "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

def mime_for(filename: str, supplied: str | None = None) -> str:
    # Never trust a client-supplied MIME type for content decisions or inline rendering.
    return MIME_BY_EXTENSION.get(extension_of(filename), "application/octet-stream")

async def read_upload(file: UploadFile, max_bytes: int = MAX_UPLOAD_BYTES) -> bytes:
    data = await file.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise HTTPException(413, f"File exceeds the {max_bytes // (1024 * 1024)} MB limit")
    if not data:
        raise HTTPException(400, "Empty files are not accepted")
    # Conversion/preview jobs must be isolated in a future worker; nothing is executed here.
    return data
