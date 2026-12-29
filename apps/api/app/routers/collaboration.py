from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..auth import get_current_user, get_optional_user
from ..db import get_db
from ..models import (User, Project, Collaborator, Comment, Proposal, DesignVariation,
                      Activity, Report)
from ..schemas import (CommentCreate, ProposalCreate, ProposalUpdate, CollaboratorCreate,
                       VariationCreate, ReportCreate)
from ..permissions import get_project, project_role, audit
from ..serializers import comment_out, variation_out, public_user_out

router = APIRouter(tags=["collaboration"])

@router.get("/api/projects/{project_id}/collaborators")
def list_collaborators(project_id: str, current: User | None = Depends(get_optional_user), db: Session = Depends(get_db)):
    project = get_project(db, project_id, current)
    result = []
    for c in db.query(Collaborator).filter(Collaborator.project_id == project.id).all():
        user = db.get(User, c.user_id)
        if user:
            result.append({**public_user_out(user), "project_role": c.role})
    return result

@router.post("/api/projects/{project_id}/collaborators", status_code=201)
def add_collaborator(project_id: str, payload: CollaboratorCreate, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = get_project(db, project_id, current, write=True)
    if project_role(db, project, current) != "owner":
        raise HTTPException(403, "Only the project owner can manage collaborators")
    user = db.query(User).filter(User.username == payload.username).first()
    if not user:
        raise HTTPException(404, "User not found")
    existing = db.query(Collaborator).filter(Collaborator.project_id == project.id, Collaborator.user_id == user.id).first()
    if existing:
        existing.role = payload.role
    else:
        db.add(Collaborator(project_id=project.id, user_id=user.id, role=payload.role))
    audit(db, current, "collaborator.added", f"{project.id}:{user.username}:{payload.role}")
    db.commit()
    return {"ok": True, "username": user.username, "role": payload.role}

@router.delete("/api/projects/{project_id}/collaborators/{user_id}")
def remove_collaborator(project_id: str, user_id: str, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = get_project(db, project_id, current, write=True)
    if project_role(db, project, current) != "owner":
        raise HTTPException(403, "Only the project owner can manage collaborators")
    existing = db.query(Collaborator).filter(Collaborator.project_id == project.id, Collaborator.user_id == user_id).first()
    if existing:
        db.delete(existing); db.commit()
    return {"ok": True}

@router.get("/api/projects/{project_id}/comments")
def list_comments(project_id: str, current: User | None = Depends(get_optional_user), db: Session = Depends(get_db)):
    project = get_project(db, project_id, current)
    return [comment_out(c, db.get(User, c.author_id)) for c in
            db.query(Comment).filter(Comment.project_id == project.id).order_by(Comment.created_at.asc()).all()]

@router.post("/api/projects/{project_id}/comments", status_code=201)
def add_comment(project_id: str, payload: CommentCreate, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = get_project(db, project_id, current)
    if payload.file_id:
        from ..models import ProjectFile
        if not db.query(ProjectFile).filter(ProjectFile.id == payload.file_id, ProjectFile.project_id == project.id).first():
            raise HTTPException(400, "Comment file does not belong to this project")
    comment = Comment(project_id=project.id, author_id=current.id, body=payload.body.strip(), file_id=payload.file_id)
    db.add(comment); db.flush()
    db.add(Activity(project_id=project.id, user_id=current.id, action="comment.added", detail=comment.id))
    audit(db, current, "comment.added", comment.id)
    db.commit()
    return comment_out(comment, current)

@router.get("/api/projects/{project_id}/proposals")
def list_proposals(project_id: str, current: User | None = Depends(get_optional_user), db: Session = Depends(get_db)):
    project = get_project(db, project_id, current)
    result = []
    for p in db.query(Proposal).filter(Proposal.project_id == project.id).order_by(Proposal.created_at.desc()).all():
        author = db.get(User, p.author_id)
        result.append({"id": p.id, "title": p.title, "description": p.description, "status": p.status,
                       "author": public_user_out(author) if author else None, "created_at": p.created_at.isoformat() + "Z"})
    return result

@router.post("/api/projects/{project_id}/proposals", status_code=201)
def create_proposal(project_id: str, payload: ProposalCreate, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = get_project(db, project_id, current, write=True)
    proposal = Proposal(project_id=project.id, author_id=current.id, title=payload.title, description=payload.description)
    db.add(proposal); db.flush()
    db.add(Activity(project_id=project.id, user_id=current.id, action="proposal.created", detail=proposal.id))
    audit(db, current, "proposal.created", proposal.id)
    db.commit()
    return {"id": proposal.id, "title": proposal.title, "description": proposal.description, "status": proposal.status}

@router.patch("/api/projects/{project_id}/proposals/{proposal_id}")
def update_proposal(project_id: str, proposal_id: str, payload: ProposalUpdate, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = get_project(db, project_id, current, write=True)
    proposal = db.query(Proposal).filter(Proposal.id == proposal_id, Proposal.project_id == project.id).first()
    if not proposal:
        raise HTTPException(404, "Proposal not found")
    proposal.status = payload.status
    audit(db, current, "proposal.updated", f"{proposal.id}:{proposal.status}")
    db.commit()
    return {"id": proposal.id, "status": proposal.status}

@router.get("/api/projects/{project_id}/variations")
def list_variations(project_id: str, current: User | None = Depends(get_optional_user), db: Session = Depends(get_db)):
    project = get_project(db, project_id, current)
    return [variation_out(v) for v in db.query(DesignVariation).filter(DesignVariation.project_id == project.id).all()]

@router.post("/api/projects/{project_id}/variations", status_code=201)
def create_variation(project_id: str, payload: VariationCreate, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = get_project(db, project_id, current, write=True)
    if payload.revision_id:
        from ..models import Revision
        if not db.query(Revision).filter(Revision.id == payload.revision_id, Revision.project_id == project.id).first():
            raise HTTPException(400, "Revision does not belong to this project")
    variation = DesignVariation(project_id=project.id, author_id=current.id, name=payload.name,
                                description=payload.description, revision_id=payload.revision_id)
    db.add(variation); db.flush()
    audit(db, current, "variation.created", variation.id)
    db.commit()
    return variation_out(variation)

@router.post("/api/reports", status_code=201)
def create_report(payload: ReportCreate, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if payload.project_id:
        get_project(db, payload.project_id, current)
    report = Report(reporter_id=current.id, project_id=payload.project_id, reason=payload.reason)
    db.add(report); db.flush()
    audit(db, current, "content.reported", report.id)
    db.commit()
    return {"id": report.id, "status": report.status}

@router.get("/api/activity")
def recent_activity(current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Only return activity for projects the signed-in user can actually read.
    result = []
    for a in db.query(Activity).order_by(Activity.created_at.desc()).limit(100).all():
        if a.project_id:
            project = db.get(Project, a.project_id)
            if not project or not project_role(db, project, current):
                continue
        result.append({"id": a.id, "action": a.action, "detail": a.detail, "created_at": a.created_at.isoformat() + "Z"})
    return result
