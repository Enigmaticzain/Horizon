from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..auth import get_current_user, get_optional_user
from ..db import get_db
from ..models import User, Project, Follow
from ..schemas import ProfileUpdate
from ..serializers import public_user_out, user_out, project_out
from ..permissions import audit, project_role

router = APIRouter(prefix="/api/users", tags=["users"])

@router.get("")
def list_users(q: str = Query(default="", max_length=100), db: Session = Depends(get_db)):
    query = db.query(User)
    if q:
        pattern = f"%{q}%"
        query = query.filter((User.username.ilike(pattern)) | (User.display_name.ilike(pattern)))
    return [public_user_out(u) for u in query.order_by(User.username).limit(50)]

@router.get("/{username}")
def get_user(username: str, current: User | None = Depends(get_optional_user), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise HTTPException(404, "User not found")
    projects = db.query(Project).filter(Project.owner_id == user.id).all()
    visible = []
    for project in projects:
        if project_role(db, project, current):
            visible.append(project_out(project, user))
    follower_count = db.query(Follow).filter(Follow.target_id == user.id).count()
    following_count = db.query(Follow).filter(Follow.follower_id == user.id).count()
    result = public_user_out(user)
    is_following = bool(current and db.query(Follow).filter(Follow.follower_id == current.id, Follow.target_id == user.id).first())
    result.update({"projects": visible, "follower_count": follower_count, "following_count": following_count, "is_following": is_following})
    if current and current.id == user.id:
        result["email"] = user.email
        result["storage_used_bytes"] = user.storage_used_bytes
        result["storage_quota_bytes"] = user.storage_quota_bytes
    return result

@router.put("/me")
def update_profile(payload: ProfileUpdate, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if payload.display_name is not None:
        current.display_name = payload.display_name.strip() or current.username
    if payload.bio is not None:
        current.bio = payload.bio
    audit(db, current, "user.profile_updated")
    db.commit()
    return user_out(current)

@router.post("/{username}/follow", status_code=201)
def follow(username: str, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    target = db.query(User).filter(User.username == username).first()
    if not target:
        raise HTTPException(404, "User not found")
    if target.id == current.id:
        raise HTTPException(400, "You cannot follow yourself")
    existing = db.query(Follow).filter(Follow.follower_id == current.id, Follow.target_id == target.id).first()
    if not existing:
        db.add(Follow(follower_id=current.id, target_id=target.id))
        audit(db, current, "user.followed", target.username)
        db.commit()
    return {"ok": True, "following": True}

@router.delete("/{username}/follow")
def unfollow(username: str, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    target = db.query(User).filter(User.username == username).first()
    if not target:
        raise HTTPException(404, "User not found")
    existing = db.query(Follow).filter(Follow.follower_id == current.id, Follow.target_id == target.id).first()
    if existing:
        db.delete(existing)
        audit(db, current, "user.unfollowed", target.username)
        db.commit()
    return {"ok": True, "following": False}
