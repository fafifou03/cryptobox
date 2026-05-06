from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import FileRecord


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def ensure_storage_dir() -> Path:
    settings = get_settings()
    settings.storage_dir.mkdir(parents=True, exist_ok=True)
    return settings.storage_dir


def store_encrypted_file(stored_filename: str, content: bytes) -> Path:
    storage_dir = ensure_storage_dir()
    path = storage_dir / stored_filename
    path.write_bytes(content)
    return path


def read_encrypted_file(stored_filename: str) -> bytes:
    return (ensure_storage_dir() / stored_filename).read_bytes()


def remove_stored_file(stored_filename: str) -> None:
    path = ensure_storage_dir() / stored_filename
    if path.exists():
        path.unlink()


def is_expired(record: FileRecord) -> bool:
    expires_at = record.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    return expires_at <= utc_now()


def has_reached_download_limit(record: FileRecord) -> bool:
    return record.max_downloads is not None and record.download_count >= record.max_downloads


def is_publicly_available(record: FileRecord) -> bool:
    if not record.is_available:
        return False
    if is_expired(record):
        return False
    if has_reached_download_limit(record):
        return False
    return (ensure_storage_dir() / record.stored_filename).exists()


def cleanup_expired_files(db: Session) -> int:
    expired_records = (
        db.query(FileRecord)
        .filter(FileRecord.is_available.is_(True), FileRecord.expires_at <= utc_now())
        .all()
    )

    for record in expired_records:
        record.is_available = False
        remove_stored_file(record.stored_filename)

    if expired_records:
        db.commit()

    return len(expired_records)
