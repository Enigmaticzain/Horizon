import hashlib
from datetime import datetime, timedelta
import bcrypt
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from .config import settings
from .db import get_db
from .models import User
oauth2 = OAuth2PasswordBearer(tokenUrl="/api/auth/login", auto_error=False)

def _prehash(password: str) -> bytes:
    # bcrypt has a 72-byte input limit. Pre-hashing supports long passwords without
    # silent truncation; the fallback verifies legacy direct-bcrypt hashes.
    return hashlib.sha256(password.encode("utf-8")).digest()

def hash_pw(password: str) -> str:
    return bcrypt.hashpw(_prehash(password), bcrypt.gensalt()).decode("ascii")

def verify_pw(password: str, hashed: str) -> bool:
    try:
        if bcrypt.checkpw(_prehash(password), hashed.encode("ascii")):
            return True
    except (ValueError, TypeError):
        pass
    try:
        return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("ascii"))
    except (ValueError, TypeError):
        return False
def create_token(user_id: str) -> str:
    exp = datetime.utcnow() + timedelta(days=7)
    return jwt.encode({"sub": user_id, "exp": exp}, settings.SECRET_KEY, algorithm="HS256")
def get_current_user(token: str = Depends(oauth2), db: Session = Depends(get_db)) -> User:
    if not token: raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Not authenticated")
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        uid = payload.get("sub")
    except Exception:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid token")
    user = db.query(User).filter(User.id == uid).first()
    if not user: raise HTTPException(status.HTTP_401_UNAUTHORIZED, "User not found")
    return user
def get_optional_user(token: str = Depends(oauth2), db: Session = Depends(get_db)):
    if not token: return None
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        return db.query(User).filter(User.id == payload.get("sub")).first()
    except Exception:
        return None
