"""Creates demo admin and staff accounts. Change the passwords before real use."""
import os
from app.database import Base, SessionLocal, engine
from app.models import User
from app.security import hash_password

Base.metadata.create_all(engine)
password = os.getenv("SEED_PASSWORD", "Campus@123")
with SessionLocal() as db:
    for name, email, role in [("Admin", "admin@campus.edu", "admin"),
                              ("Ravi (Electrical)", "ravi@campus.edu", "staff"),
                              ("Neha (IT)", "neha@campus.edu", "staff")]:
        if not db.query(User).filter_by(email=email).first():
            db.add(User(name=name, email=email, role=role, password_hash=hash_password(password)))
    db.commit()
print("Seeded: admin@campus.edu, ravi@campus.edu, neha@campus.edu")
