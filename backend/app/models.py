from datetime import datetime, timezone
from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column as col, relationship
from .database import Base

def now():
    return datetime.now(timezone.utc).replace(tzinfo=None)

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = col(primary_key=True)
    name: Mapped[str] = col(String(80))
    email: Mapped[str] = col(String(120), unique=True, index=True)
    password_hash: Mapped[str]
    role: Mapped[str] = col(default="student")  # student | staff | admin

class Complaint(Base):
    __tablename__ = "complaints"
    id: Mapped[int] = col(primary_key=True)
    title: Mapped[str] = col(String(120))
    description: Mapped[str]
    category: Mapped[str]
    status: Mapped[str] = col(default="pending", index=True)
    image: Mapped[str | None]
    student_id: Mapped[int] = col(ForeignKey("users.id"))
    staff_id: Mapped[int | None] = col(ForeignKey("users.id"))
    created_at: Mapped[datetime] = col(default=now)
    resolved_at: Mapped[datetime | None]

    student: Mapped[User] = relationship(foreign_keys=[student_id])
    staff: Mapped[User | None] = relationship(foreign_keys=[staff_id])
    updates: Mapped[list["Update"]] = relationship(cascade="all, delete-orphan", order_by="Update.id")

class Update(Base):
    """History: who changed a complaint, to what, and why."""
    __tablename__ = "updates"
    id: Mapped[int] = col(primary_key=True)
    complaint_id: Mapped[int] = col(ForeignKey("complaints.id"))
    user_id: Mapped[int] = col(ForeignKey("users.id"))
    status: Mapped[str]
    note: Mapped[str] = col(default="")
    created_at: Mapped[datetime] = col(default=now)
    user: Mapped[User] = relationship()
