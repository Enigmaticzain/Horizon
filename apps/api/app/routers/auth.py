from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from ..auth import hash_pw, verify_pw, create_token, get_current_user
from ..db import get_db
from ..models import User, AuditLog
from ..schemas import RegisterRequest, LoginRequest
from ..serializers import user_out
from ..permissions import audit
from ..rate_limit import auth_limiter, client_key

router = APIRouter(prefix="/api/auth", tags=["authentication"])

@router.post("/register", status_code=201)
def register(payload: RegisterRequest, request: Request, db: Session = Depends(get_db)):
    auth_limiter.check(client_key(request))
    existing = db.query(User).filter((User.email == str(payload.email).lower()) | (User.username == payload.username)).first()
    if existing:
        raise HTTPException(409, "Email or username already registered")
    user = User(email=str(payload.email).lower(), username=payload.username,
                hashed_password=hash_pw(payload.password), display_name=payload.display_name or payload.username)
    db.add(user)
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(409, "Email or username already registered")
    audit(db, user, "user.registered", user.username)
    db.commit()
    return {"token": create_token(user.id), "user": user_out(user)}

@router.post("/login")
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    auth_limiter.check(client_key(request))
    identity = payload.username.strip().lower()
    user = db.query(User).filter((User.email == identity) | (User.username == identity)).first()
    if not user or not verify_pw(payload.password, user.hashed_password):
        raise HTTPException(401, "Invalid username/email or password")
    audit(db, user, "user.login")
    db.commit()
    return {"token": create_token(user.id), "user": user_out(user)}

@router.get("/me")
def me(current: User = Depends(get_current_user)):
    return user_out(current)

@router.post("/logout")
def logout(current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # JWTs are stateless; clients discard their token. This event is useful for audits.
    audit(db, current, "user.logout")
    db.commit()
    return {"ok": True}
