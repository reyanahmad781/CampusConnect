
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, engine
from .routes import admin, auth, complaints

Base.metadata.create_all(engine)

app = FastAPI(title="CampusConnect API")

# Allow Vercel frontend to communicate with Render backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://campus-connect-ten-gilt.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for module in (auth, complaints, admin):
    app.include_router(module.router)


@app.get("/")
def home():
    return {"message": "CampusConnect API is running"}
