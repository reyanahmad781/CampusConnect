import hashlib, hmac, os, secrets
from datetime import datetime, timedelta, timezone
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
from .database import get_db
from .models import User

# Without SECRET_KEY, a random key is used and logins reset on restart.
SECRET = os.getenv("SECRET_KEY") or secrets.token_hex(32)

def hash_password(password: str, salt: str | None = None) -> str:
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 600_000).hex()
    return f"{salt}${digest}"

def verify_password(password: str, stored: str) -> bool:
    return hmac.compare_digest(hash_password(password, stored.split("$")[0]), stored)

def make_token(user: User) -> str:
    exp = datetime.now(timezone.utc) + timedelta(hours=8)
    return jwt.encode({"sub": str(user.id), "exp": exp}, SECRET, algorithm="HS256")

def current_user(cred: HTTPAuthorizationCredentials = Depends(HTTPBearer()),
                 db: Session = Depends(get_db)) -> User:
    try:
        user = db.get(User, int(jwt.decode(cred.credentials, SECRET, algorithms=["HS256"])["sub"]))
    except jwt.PyJWTError:
        user = None
    if not user:
        raise HTTPException(401, "Please log in again")
    return user

def require(*roles: str):
    """Role-based access: allow only the listed roles."""
    def check(user: User = Depends(current_user)):
        if user.role not in roles:
            raise HTTPException(403, "You don't have access to this")
        return user
    return check
