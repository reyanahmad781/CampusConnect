from typing import Literal
from pydantic import BaseModel, Field

EMAIL = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

class LoginIn(BaseModel):
    email: str = Field(pattern=EMAIL, max_length=120)
    password: str = Field(min_length=8, max_length=128)

class RegisterIn(LoginIn):
    name: str = Field(min_length=2, max_length=80)

class AssignIn(BaseModel):
    staff_id: int

class StatusIn(BaseModel):
    status: Literal["in_progress", "resolved", "rejected"]
    note: str = Field("", max_length=500)

def user_out(u):
    return u and {"id": u.id, "name": u.name, "email": u.email, "role": u.role}

def complaint_out(c):
    return {
        "id": c.id, "title": c.title, "description": c.description, "category": c.category,
        "status": c.status, "has_image": bool(c.image), "created_at": c.created_at.isoformat() + "Z",
        "student": c.student.name, "staff": c.staff.name if c.staff else None, "staff_id": c.staff_id,
        "updates": [{"status": x.status, "note": x.note, "by": x.user.name,
                     "at": x.created_at.isoformat() + "Z"} for x in c.updates],
    }
