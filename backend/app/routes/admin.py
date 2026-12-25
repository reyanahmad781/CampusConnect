from collections import Counter
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Complaint, Update, User
from ..schemas import AssignIn, complaint_out, user_out
from ..security import require

router = APIRouter(prefix="/api/admin", tags=["admin"])
admin = require("admin")

@router.get("/staff")
def staff(_: User = Depends(admin), db: Session = Depends(get_db)):
    return [user_out(u) for u in db.scalars(select(User).where(User.role == "staff"))]

@router.patch("/complaints/{cid}/assign")
def assign(cid: int, data: AssignIn, me: User = Depends(admin), db: Session = Depends(get_db)):
    c, s = db.get(Complaint, cid), db.get(User, data.staff_id)
    if not c or not s or s.role != "staff":
        raise HTTPException(404, "Complaint or staff member not found")
    if c.status in ("resolved", "rejected"):
        raise HTTPException(409, "This complaint is already closed")
    c.staff_id, c.status = s.id, "assigned"
    c.updates.append(Update(user_id=me.id, status="assigned", note=f"Assigned to {s.name}"))
    db.commit()
    return complaint_out(c)

@router.get("/analytics")
def analytics(_: User = Depends(admin), db: Session = Depends(get_db)):
    rows = db.scalars(select(Complaint)).all()
    hours = [(c.resolved_at - c.created_at).total_seconds() / 3600 for c in rows if c.resolved_at]
    return {
        "total": len(rows),
        "avg_hours": round(sum(hours) / len(hours), 1) if hours else None,
        "by_status": Counter(c.status for c in rows),
        "by_category": Counter(c.category for c in rows),
        "open_by_staff": Counter(c.staff.name for c in rows
                                 if c.staff and c.status in ("assigned", "in_progress")),
    }
