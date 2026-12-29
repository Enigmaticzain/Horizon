from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..auth import get_current_user, get_optional_user
from ..db import get_db
from ..models import Organization, OrgMember, User, Project
from ..schemas import OrganizationCreate
from ..serializers import organization_out, public_user_out, project_out
from ..permissions import audit, project_role

router = APIRouter(prefix="/api/organizations", tags=["organizations"])

@router.post("", status_code=201)
def create_organization(payload: OrganizationCreate, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if db.query(Organization).filter(Organization.slug == payload.slug).first():
        raise HTTPException(409, "Organization slug already exists")
    org = Organization(name=payload.name, slug=payload.slug, description=payload.description, owner_id=current.id)
    db.add(org)
    db.flush()
    db.add(OrgMember(org_id=org.id, user_id=current.id, role="owner"))
    audit(db, current, "organization.created", org.slug)
    db.commit()
    return organization_out(org)

@router.get("")
def list_organizations(db: Session = Depends(get_db)):
    return [organization_out(o) for o in db.query(Organization).order_by(Organization.name).all()]

@router.get("/{slug}")
def organization_detail(slug: str, current: User | None = Depends(get_optional_user), db: Session = Depends(get_db)):
    org = db.query(Organization).filter(Organization.slug == slug).first()
    if not org:
        raise HTTPException(404, "Organization not found")
    members = db.query(OrgMember).filter(OrgMember.org_id == org.id).all()
    member_users = [db.get(User, m.user_id) for m in members]
    projects = []
    for project in db.query(Project).filter(Project.org_id == org.id).all():
        if project_role(db, project, current):
            projects.append(project_out(project, db.get(User, project.owner_id)))
    return {**organization_out(org), "members": [public_user_out(u) | {"membership_role": m.role} for u, m in zip(member_users, members) if u], "projects": projects}

@router.post("/{slug}/members", status_code=201)
def add_member(slug: str, username: str, role: str = "member", current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    org = db.query(Organization).filter(Organization.slug == slug).first()
    if not org:
        raise HTTPException(404, "Organization not found")
    membership = db.query(OrgMember).filter(OrgMember.org_id == org.id, OrgMember.user_id == current.id).first()
    if not membership or membership.role not in {"owner", "admin"}:
        raise HTTPException(403, "Organization administrator access required")
    if role not in {"admin", "member", "viewer"}:
        raise HTTPException(400, "Invalid organization role")
    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise HTTPException(404, "User not found")
    existing = db.query(OrgMember).filter(OrgMember.org_id == org.id, OrgMember.user_id == user.id).first()
    if existing:
        existing.role = role
    else:
        db.add(OrgMember(org_id=org.id, user_id=user.id, role=role))
    audit(db, current, "organization.member_added", f"{org.slug}:{username}:{role}")
    db.commit()
    return {"ok": True}
