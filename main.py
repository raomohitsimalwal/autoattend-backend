from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from routes import auth, students, attendance
from database import connect_db, close_db
from utils.auth_utils import create_default_admin
import os


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_db()
    await create_default_admin()
    yield
    await close_db()


app = FastAPI(title="AutoAttend API", version="1.0.0", lifespan=lifespan)

origins = os.getenv("ALLOWED_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router,       prefix="/api/auth",       tags=["Auth"])
app.include_router(students.router,   prefix="/api/students",   tags=["Students"])
app.include_router(attendance.router, prefix="/api/attendance", tags=["Attendance"])


@app.get("/")
async def root():
    return {"message": "AutoAttend API running", "version": "1.0.0"}


@app.get("/health")
async def health():
    return {"status": "ok"}
