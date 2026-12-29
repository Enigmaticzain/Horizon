import re
import uuid
from copy import deepcopy
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..auth import get_current_user, get_optional_user
from ..db import get_db
from ..models import (User, Project, Asset, ProjectFile, Revision, Collaborator,
                      Comment, Proposal, DesignVariation, Activity, Organization, OrgMember)
from ..schemas import ProjectCreate, ProjectUpdate, RevisionCreate
from ..serializers import (project_out, public_user_out, file_out, revision_out,
                           comment_out, variation_out)
from ..permissions import get_project, project_role, audit

router = APIRouter(prefix="/api/projects", tags=["projects"])


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-") or "project"
    return f"{slug}-{uuid.uuid4().hex[:6]}"


def owner_for(db: Session, project: Project) -> User | None:
    return db.get(User, project.owner_id)


def snapshot_for(db: Session, project: Project) -> dict:
    files = []
    for pf in db.query(ProjectFile).filter(ProjectFile.project_id == project.id).all():
        asset = db.get(Asset, pf.asset_id)
        if asset:
            files.append({"path": pf.path, "asset_id": asset.id, "sha256": asset.sha256,
                          "filename": asset.filename, "size": asset.size})
    return {"schema_version": "1.0", "manifest": deepcopy(project.manifest or {}), "files": files}


def make_revision(db: Session, project: Project, author: User, message: str, parent_id: str | None = None) -> Revision:
    latest = db.query(Revision).filter(Revision.project_id == project.id).order_by(Revision.created_at.desc()).first()
    revision = Revision(project_id=project.id, author_id=author.id, message=message,
                        parent_id=parent_id or (latest.id if latest else None), snapshot=snapshot_for(db, project))
    db.add(revision)
    db.flush()
    for pf in db.query(ProjectFile).filter(ProjectFile.project_id == project.id).all():
        pf.revision_id = revision.id
    return revision


def detail(db: Session, project: Project, current: User | None) -> dict:
    owner = owner_for(db, project)
    files = []
    for pf in db.query(ProjectFile).filter(ProjectFile.project_id == project.id).order_by(ProjectFile.path).all():
        asset = db.get(Asset, pf.asset_id)
        if asset:
            files.append(file_out(pf, asset))
    revisions = [revision_out(r, db.get(User, r.author_id)) for r in
                 db.query(Revision).filter(Revision.project_id == project.id).order_by(Revision.created_at.desc()).all()]
    collaborators = []
    for c in db.query(Collaborator).filter(Collaborator.project_id == project.id).all():
        u = db.get(User, c.user_id)
        if u:
            collaborators.append({**public_user_out(u), "project_role": c.role})
    proposals = []
    for p in db.query(Proposal).filter(Proposal.project_id == project.id).order_by(Proposal.created_at.desc()).all():
        proposals.append({"id": p.id, "title": p.title, "description": p.description, "status": p.status,
                          "author": public_user_out(db.get(User, p.author_id)) if db.get(User, p.author_id) else None,
                          "created_at": p.created_at.isoformat() + "Z"})
    comments = [comment_out(c, db.get(User, c.author_id)) for c in
                db.query(Comment).filter(Comment.project_id == project.id).order_by(Comment.created_at.asc()).all()]
    variations = [variation_out(v) for v in db.query(DesignVariation).filter(DesignVariation.project_id == project.id).order_by(DesignVariation.created_at.desc()).all()]
    role = project_role(db, project, current)
    return {**project_out(project, owner, len(files)), "files": files, "revisions": revisions,
            "collaborators": collaborators, "proposals": proposals, "comments": comments,
            "variations": variations, "current_user_role": role}


def visible_projects(db: Session, current: User | None, q: str = "", category: str = "") -> list[Project]:
    query = db.query(Project).order_by(Project.updated_at.desc())
    if q:
        pattern = f"%{q}%"
        query = query.filter((Project.name.ilike(pattern)) | (Project.description.ilike(pattern)) | (Project.category.ilike(pattern)))
    if category:
        query = query.filter(Project.category == category)
    result = []
    for project in query.all():
        if project_role(db, project, current):
            result.append(project)
    return result

@router.get("")
def list_projects(q: str = Query(default="", max_length=100), category: str = Query(default="", max_length=64),
                  current: User | None = Depends(get_optional_user), db: Session = Depends(get_db)):
    projects = visible_projects(db, current, q, category)
    return [project_out(p, owner_for(db, p), db.query(ProjectFile).filter(ProjectFile.project_id == p.id).count()) for p in projects]

@router.get("/search")
def search_projects(q: str = Query(default="", max_length=100), current: User | None = Depends(get_optional_user), db: Session = Depends(get_db)):
    return list_projects(q=q, current=current, db=db)

@router.post("", status_code=201)
def create_project(payload: ProjectCreate, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    org_id = payload.org_id
    if org_id:
        org = db.get(Organization, org_id)
        if not org:
            raise HTTPException(404, "Organization not found")
        membership = db.query(OrgMember).filter(OrgMember.org_id == org_id, OrgMember.user_id == current.id).first()
        if not membership or membership.role not in {"owner", "admin"}:
            raise HTTPException(403, "Organization owner or administrator access required")
    slug = payload.slug.lower().strip() if payload.slug else slugify(payload.name)
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", slug):
        raise HTTPException(400, "Slug may contain letters, numbers, underscores, and hyphens")
    if db.query(Project).filter(Project.slug == slug).first():
        raise HTTPException(409, "Project slug already exists")
    project = Project(owner_id=current.id, org_id=org_id, name=payload.name.strip(), slug=slug,
                      description=payload.description, category=payload.category, tags=payload.tags,
                      visibility=payload.visibility, license=payload.license, manifest=payload.manifest)
    db.add(project); db.flush()
    make_revision(db, project, current, "Initial project manifest")
    audit(db, current, "project.created", project.slug)
    db.commit()
    return detail(db, project, current)

@router.get("/{project_id}")
def project_detail(project_id: str, current: User | None = Depends(get_optional_user), db: Session = Depends(get_db)):
    project = get_project(db, project_id, current)
    return detail(db, project, current)

@router.patch("/{project_id}")
def update_project(project_id: str, payload: ProjectUpdate, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = get_project(db, project_id, current, write=True)
    values = payload.model_dump(exclude_unset=True)
    for key, value in values.items():
        setattr(project, key, value)
    audit(db, current, "project.updated", project.slug)
    db.commit()
    return detail(db, project, current)

@router.post("/{project_id}/duplicate", status_code=201)
def duplicate_project(project_id: str, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    source = get_project(db, project_id, current)
    if source.owner_id != current.id and source.license.lower() in {"all rights reserved", "proprietary"}:
        raise HTTPException(403, "This project's license does not permit duplication")
    slug = slugify(source.name + " copy")
    copy = Project(owner_id=current.id, name=source.name + " (copy)", slug=slug,
                   description=source.description, category=source.category, tags=deepcopy(source.tags or []),
                   visibility="private", license=source.license, manifest=deepcopy(source.manifest or {}))
    db.add(copy); db.flush()
    for pf in db.query(ProjectFile).filter(ProjectFile.project_id == source.id).all():
        db.add(ProjectFile(project_id=copy.id, asset_id=pf.asset_id, path=pf.path, uploaded_by=current.id))
    make_revision(db, copy, current, f"Duplicated from {source.name}")
    audit(db, current, "project.duplicated", f"{source.id}->{copy.id}")
    db.commit()
    return detail(db, copy, current)

@router.get("/{project_id}/revisions")
def list_revisions(project_id: str, current: User | None = Depends(get_optional_user), db: Session = Depends(get_db)):
    project = get_project(db, project_id, current)
    return [revision_out(r, db.get(User, r.author_id)) for r in
            db.query(Revision).filter(Revision.project_id == project.id).order_by(Revision.created_at.desc()).all()]

@router.post("/{project_id}/revisions", status_code=201)
def create_revision(project_id: str, payload: RevisionCreate, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = get_project(db, project_id, current, write=True)
    revision = make_revision(db, project, current, payload.message or "Engineering revision")
    audit(db, current, "revision.created", revision.id)
    db.commit()
    return revision_out(revision, current)

@router.get("/{project_id}/revisions/{revision_id}")
def revision_detail(project_id: str, revision_id: str, current: User | None = Depends(get_optional_user), db: Session = Depends(get_db)):
    project = get_project(db, project_id, current)
    revision = db.query(Revision).filter(Revision.id == revision_id, Revision.project_id == project.id).first()
    if not revision:
        raise HTTPException(404, "Revision not found")
    return revision_out(revision, db.get(User, revision.author_id))

@router.post("/{project_id}/revisions/{revision_id}/restore", status_code=201)
def restore_revision(project_id: str, revision_id: str, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = get_project(db, project_id, current, write=True)
    revision = db.query(Revision).filter(Revision.id == revision_id, Revision.project_id == project.id).first()
    if not revision:
        raise HTTPException(404, "Revision not found")
    snapshot = revision.snapshot or {}
    desired_files = snapshot.get("files", [])
    # Validate the complete historical snapshot before changing the working tree.
    assets_by_path = {}
    for item in desired_files:
        asset = db.query(Asset).filter(Asset.sha256 == item.get("sha256")).first()
        if not asset:
            raise HTTPException(409, "A historical asset is no longer available")
        assets_by_path[item["path"]] = asset
    desired_paths = set(assets_by_path)
    for pf in db.query(ProjectFile).filter(ProjectFile.project_id == project.id).all():
        if pf.path not in desired_paths:
            db.delete(pf)
    for path, asset in assets_by_path.items():
        pf = db.query(ProjectFile).filter(ProjectFile.project_id == project.id, ProjectFile.path == path).first()
        if pf:
            pf.asset_id = asset.id
        else:
            db.add(ProjectFile(project_id=project.id, asset_id=asset.id, path=path, uploaded_by=current.id))
    db.flush()
    project.manifest = deepcopy(snapshot.get("manifest", {}))
    restored = make_revision(db, project, current, f"Restored revision {revision_id[:8]}")
    audit(db, current, "revision.restored", revision.id)
    db.commit()
    return revision_out(restored, current)

@router.get("/{project_id}/activity")
def project_activity(project_id: str, current: User | None = Depends(get_optional_user), db: Session = Depends(get_db)):
    project = get_project(db, project_id, current)
    activities = db.query(Activity).filter(Activity.project_id == project.id).order_by(Activity.created_at.desc()).limit(100).all()
    return [{"id": a.id, "action": a.action, "detail": a.detail, "created_at": a.created_at.isoformat() + "Z",
             "user": public_user_out(db.get(User, a.user_id)) if db.get(User, a.user_id) else None} for a in activities]
