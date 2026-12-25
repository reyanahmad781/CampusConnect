from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User
from ..schemas import LoginIn, RegisterIn, user_out
from ..security import current_user, hash_password, make_token, verify_password

router = APIRouter(prefix="/api/auth", tags=["auth"])

def find(db: Session, email: str):
    return db.scalar(select(User).where(User.email == email.lower()))

@router.post("/register", status_code=201)
def register(data: RegisterIn, db: Session = Depends(get_db)):
    if find(db, data.email):
        raise HTTPException(409, "This email is already registered")
    # Role is never taken from the request: public sign-up is students only
    user = User(name=data.name.strip(), email=data.email.lower(),
                password_hash=hash_password(data.password), role="student")
    db.add(user)
    db.commit()
    return {"token": make_token(user), "user": user_out(user)}

@router.post("/login")
def login(data: LoginIn, db: Session = Depends(get_db)):
    user = find(db, data.email)
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Wrong email or password")
    return {"token": make_token(user), "user": user_out(user)}

@router.get("/me")
def me(user: User = Depends(current_user)):
    return user_out(user)
