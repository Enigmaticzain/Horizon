from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from .models import User, Project, Collaborator, Organization, OrgMember


def project_role(db: Session, project: Project, user: User | None) -> str | None:
    """Return the effective role without exposing private project metadata."""
    if user is None:
        return "public" if project.visibility == "public" else None
    if project.owner_id == user.id:
        return "owner"
    collaboration = db.query(Collaborator).filter(
        Collaborator.project_id == project.id, Collaborator.user_id == user.id
    ).first()
    if collaboration:
        return collaboration.role
    if project.org_id:
        membership = db.query(OrgMember).filter(
            OrgMember.org_id == project.org_id, OrgMember.user_id == user.id
        ).first()
        if membership:
            return {"owner": "owner", "admin": "editor", "member": "editor", "viewer": "viewer"}.get(membership.role, "viewer")
    return "public" if project.visibility == "public" else None


def get_project(db: Session, project_id: str, user: User | None, write: bool = False) -> Project:
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Project not found")
    role = project_role(db, project, user)
    # Private projects are indistinguishable from missing projects to outsiders.
    if role is None or (write and role not in {"owner", "editor"}):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Project not found")
    return project


def require_editor(db: Session, project: Project, user: User) -> None:
    if project_role(db, project, user) not in {"owner", "editor"}:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Editor access required")


def audit(db: Session, user: User | None, action: str, detail: str = "") -> None:
    from .models import AuditLog
    db.add(AuditLog(user_id=user.id if user else None, action=action, detail=detail))
