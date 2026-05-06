from typing import Optional

from fastapi import Request
from sqlalchemy.orm import Session

from app.models import EventLog
from app.utils.security import get_client_ip


def log_event(
    db: Session,
    event_type: str,
    *,
    request: Request | None = None,
    token: Optional[str] = None,
    filename: Optional[str] = None,
    success: bool = True,
    message: str = "",
) -> EventLog:
    log = EventLog(
        event_type=event_type,
        token=token,
        filename=filename,
        ip_address=get_client_ip(request) if request else None,
        user_agent=request.headers.get("user-agent") if request else None,
        success=success,
        message=message,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log
