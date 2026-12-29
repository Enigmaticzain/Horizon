from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from ..auth import get_current_user, get_optional_user
from ..config import settings
from ..db import get_db
from ..models import User, Asset, ProjectFile
from ..permissions import get_project, audit
from ..storage import storage
from ..upload import SAFE_INLINE_MIME, validate_filename, normalize_relative_path, mime_for, read_upload
from ..serializers import file_out
from .projects import make_revision

router = APIRouter(prefix="/api/projects", tags=["engineering assets"])

@router.get("/{project_id}/files")
def list_files(project_id: str, current: User | None = Depends(get_optional_user), db: Session = Depends(get_db)):
    project = get_project(db, project_id, current)
    result = []
    for pf in db.query(ProjectFile).filter(ProjectFile.project_id == project.id).order_by(ProjectFile.path).all():
        asset = db.get(Asset, pf.asset_id)
        if asset:
            result.append(file_out(pf, asset))
    return result

@router.post("/{project_id}/files", status_code=201)
async def upload_file(project_id: str, file: UploadFile = File(...), path: str = Form(default="/"),
                      current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = get_project(db, project_id, current, write=True)
    filename = validate_filename(file.filename or "asset")
    max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    data = await read_upload(file, max_bytes=max_bytes)
    sha = __import__("hashlib").sha256(data).hexdigest()
    asset = db.query(Asset).filter(Asset.sha256 == sha).first()
    if not asset:
        if current.storage_used_bytes + len(data) > current.storage_quota_bytes:
            raise HTTPException(413, "Storage quota exceeded; remove assets or contact an administrator")
        stored_sha, stored_path = storage.put(data)
        asset = Asset(sha256=stored_sha, filename=filename, mime=mime_for(filename, file.content_type),
                      size=len(data), storage_path=stored_path)
        db.add(asset); db.flush()
        current.storage_used_bytes += len(data)
    directory = normalize_relative_path(path)
    normalized_path = ("/" + filename) if directory == "/" else f"{directory}/{filename}"
    existing = db.query(ProjectFile).filter(ProjectFile.project_id == project.id, ProjectFile.path == normalized_path).first()
    if existing:
        existing.asset_id = asset.id
        existing.uploaded_by = current.id
    else:
        existing = ProjectFile(project_id=project.id, asset_id=asset.id, path=normalized_path, uploaded_by=current.id)
        db.add(existing)
    db.flush()
    # Every upload creates an immutable snapshot, so history is useful without a separate step.
    revision = make_revision(db, project, current, f"Uploaded {normalized_path}")
    audit(db, current, "file.uploaded", f"{project.id}:{normalized_path}:{sha}")
    db.commit()
    return file_out(existing, asset) | {"revision": revision.id}

@router.get("/{project_id}/files/{file_id}/download")
def download_file(project_id: str, file_id: str, inline: bool = Query(default=False),
                  current: User | None = Depends(get_optional_user), db: Session = Depends(get_db)):
    project = get_project(db, project_id, current)
    pf = db.query(ProjectFile).filter(ProjectFile.id == file_id, ProjectFile.project_id == project.id).first()
    if not pf:
        raise HTTPException(404, "File not found")
    asset = db.get(Asset, pf.asset_id)
    if not asset or not storage.exists(asset.sha256):
        raise HTTPException(404, "Asset data not found")
    path = storage.get_path(asset.sha256)
    filename = pf.path.rstrip("/").rsplit("/", 1)[-1] or asset.filename
    media_type = mime_for(filename, asset.mime)
    safe_inline = media_type.startswith("text/") or media_type in SAFE_INLINE_MIME
    disposition = "inline" if inline and safe_inline else "attachment"
    return FileResponse(path, media_type=media_type, filename=filename,
                        content_disposition_type=disposition)

@router.delete("/{project_id}/files/{file_id}", status_code=204)
def delete_file(project_id: str, file_id: str, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = get_project(db, project_id, current, write=True)
    pf = db.query(ProjectFile).filter(ProjectFile.id == file_id, ProjectFile.project_id == project.id).first()
    if not pf:
        raise HTTPException(404, "File not found")
    db.delete(pf)
    db.flush()
    make_revision(db, project, current, "Removed project file")
    audit(db, current, "file.deleted", f"{project.id}:{pf.path}")
    db.commit()
    return None
