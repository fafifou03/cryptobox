from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.models import EventLog
from app.services.log_service import log_event
from app.utils.security import constant_time_equals, create_admin_token, verify_admin_token


router = APIRouter(prefix="/api/admin", tags=["admin"])


class AdminLoginPayload(BaseModel):
    password: str


def require_admin_token(authorization: str | None = Header(default=None)) -> None:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentification requise.")

    token = authorization.split(" ", 1)[1].strip()
    if not verify_admin_token(token):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session admin invalide.")


@router.post("/login")
def admin_login(payload: AdminLoginPayload, request: Request, db: Session = Depends(get_db)):
    settings = get_settings()
    if not constant_time_equals(payload.password, settings.admin_password):
        log_event(
            db,
            "ADMIN_LOGIN_FAILED",
            request=request,
            success=False,
            message="Connexion administrateur refusée.",
        )
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Mot de passe administrateur incorrect.")

    token = create_admin_token()
    log_event(
        db,
        "ADMIN_LOGIN_SUCCESS",
        request=request,
        success=True,
        message="Connexion administrateur réussie.",
    )
    return {"token": token}


@router.get("/logs", dependencies=[Depends(require_admin_token)])
def get_logs(db: Session = Depends(get_db)):
    logs = db.query(EventLog).order_by(EventLog.created_at.desc()).limit(150).all()
    return {
        "logs": [
            {
                "id": log.id,
                "event_type": log.event_type,
                "token": log.token,
                "filename": log.filename,
                "ip_address": log.ip_address,
                "user_agent": log.user_agent,
                "success": log.success,
                "message": log.message,
                "created_at": log.created_at.isoformat(),
            }
            for log in logs
        ]
    }
