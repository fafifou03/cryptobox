from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import SessionLocal, init_db
from app.routes import admin, files, health
from app.services.file_service import cleanup_expired_files, ensure_storage_dir


settings = get_settings()


def get_allowed_origins() -> list[str]:
    frontend_url = settings.frontend_url.rstrip("/")
    origins = {
        frontend_url,
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    }
    return sorted(origins)


@asynccontextmanager
async def lifespan(_: FastAPI):
    ensure_storage_dir()
    init_db()
    db = SessionLocal()
    try:
        cleanup_expired_files(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="CryptoBox API",
    description="API FastAPI pour le transfert de fichiers chiffré.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_allowed_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition", "X-CryptoBox-Filename"],
)


app.include_router(health.router)
app.include_router(files.router)
app.include_router(admin.router)
