import os
from pathlib import Path
from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

BASE = Path(__file__).resolve().parent.parent
UPLOADS = BASE / "uploads"
UPLOADS.mkdir(exist_ok=True)

engine = create_engine(os.getenv("DATABASE_URL", f"sqlite:///{BASE / 'campus.db'}"),
                       connect_args={"check_same_thread": False})

@event.listens_for(engine, "connect")
def enable_foreign_keys(conn, _):
    conn.execute("PRAGMA foreign_keys=ON")  # SQLite has this off by default

SessionLocal = sessionmaker(engine)

class Base(DeclarativeBase):
    pass

def get_db():
    with SessionLocal() as db:
        yield db
