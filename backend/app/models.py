from datetime import datetime, timezone

from sqlalchemy import Boolean, CheckConstraint, Column, DateTime, Integer, String, Text

from app.database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class FileRecord(Base):
    __tablename__ = "files"
    __table_args__ = (
        CheckConstraint("mode IN ('single_link', 'password')", name="ck_files_mode"),
        CheckConstraint("download_count >= 0", name="ck_files_download_count_positive"),
    )

    id = Column(Integer, primary_key=True, index=True)
    token = Column(String(128), unique=True, index=True, nullable=False)
    original_filename = Column(String(255), nullable=False)
    stored_filename = Column(String(255), unique=True, nullable=False)
    mode = Column(String(32), nullable=False)
    encryption_key = Column(Text, nullable=True)
    salt = Column(Text, nullable=True)
    nonce = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False, index=True)
    download_count = Column(Integer, default=0, nullable=False)
    max_downloads = Column(Integer, nullable=True)
    uploaded_ip = Column(String(64), nullable=True)
    file_size = Column(Integer, nullable=False)
    is_available = Column(Boolean, default=True, nullable=False)


class EventLog(Base):
    __tablename__ = "logs"

    id = Column(Integer, primary_key=True, index=True)
    event_type = Column(String(64), nullable=False, index=True)
    token = Column(String(128), nullable=True, index=True)
    filename = Column(String(255), nullable=True)
    ip_address = Column(String(64), nullable=True)
    user_agent = Column(Text, nullable=True)
    success = Column(Boolean, default=True, nullable=False)
    message = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False, index=True)
