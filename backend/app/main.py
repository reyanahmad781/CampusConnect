from fastapi import FastAPI
from .database import Base, engine
from .routes import admin, auth, complaints

Base.metadata.create_all(engine)
app = FastAPI(title="CampusConnect API")
for module in (auth, complaints, admin):
    app.include_router(module.router)
