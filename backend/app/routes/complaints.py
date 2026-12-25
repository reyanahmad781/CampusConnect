import uuid
from typing import Literal
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import UPLOADS, get_db
from ..models import Complaint, Update, User, now
from ..schemas import StatusIn, complaint_out
from ..security import current_user, require

router = APIRouter(prefix="/api/complaints", tags=["complaints"])
Category = Literal["Hostel", "Classroom", "Library", "Canteen", "IT and Wi-Fi", "Other"]

def get_allowed(cid: int, user: User, db: Session) -> Complaint:
    """Students see their own, staff see assigned ones, admins see all."""
    c = db.get(Complaint, cid)
    if not c or (user.role == "student" and c.student_id != user.id) or \
            (user.role == "staff" and c.staff_id != user.id):
        raise HTTPException(404, "Complaint not found")
    return c

def save_image(file: UploadFile) -> str:
    data = file.file.read(5 * 1024 * 1024 + 1)
    if len(data) > 5 * 1024 * 1024:
        raise HTTPException(413, "Image must be 5 MB or smaller")
    # Check the file's first bytes, not its name, which anyone can fake
    ext = ("jpg" if data.startswith(b"\xff\xd8\xff") else
           "png" if data.startswith(b"\x89PNG") else
           "webp" if data[8:12] == b"WEBP" else None)
    if not ext:
        raise HTTPException(415, "Upload a JPG, PNG or WEBP image")
    name = f"{uuid.uuid4().hex}.{ext}"
    (UPLOADS / name).write_bytes(data)
    return name

@router.get("")
def list_complaints(user: User = Depends(current_user), db: Session = Depends(get_db)):
    q = select(Complaint).order_by(Complaint.id.desc())
    if user.role == "student":
        q = q.where(Complaint.student_id == user.id)
    elif user.role == "staff":
        q = q.where(Complaint.staff_id == user.id)
    return [complaint_out(c) for c in db.scalars(q)]

@router.post("", status_code=201)
def create(title: str = Form(min_length=4, max_length=120),
           description: str = Form(min_length=10, max_length=2000),
           category: Category = Form(), image: UploadFile | None = File(None),
           user: User = Depends(require("student")), db: Session = Depends(get_db)):
    c = Complaint(title=title, description=description, category=category, student_id=user.id,
                  image=save_image(image) if image and image.filename else None)
    c.updates.append(Update(user_id=user.id, status="pending"))
    db.add(c)
    db.commit()
    return complaint_out(c)

@router.get("/{cid}/image")
def image(cid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c = get_allowed(cid, user, db)
    if not c.image:
        raise HTTPException(404, "No image")
    return FileResponse(UPLOADS / c.image)

@router.patch("/{cid}/status")
def set_status(cid: int, data: StatusIn, user: User = Depends(require("staff", "admin")),
               db: Session = Depends(get_db)):
    c = get_allowed(cid, user, db)
    allowed = ({"assigned": ["in_progress"], "in_progress": ["resolved"]} if user.role == "staff"
               else {"pending": ["rejected"], "assigned": ["rejected"]})
    if data.status not in allowed.get(c.status, []):
        raise HTTPException(409, f"Can't change from {c.status} to {data.status}")
    c.status = data.status
    if data.status == "resolved":
        c.resolved_at = now()
    c.updates.append(Update(user_id=user.id, status=data.status, note=data.note))
    db.commit()
    return complaint_out(c)
