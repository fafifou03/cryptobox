import re
import secrets
from pathlib import Path
from typing import Optional

from fastapi import Request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from app.config import get_settings


SAFE_FILENAME_PATTERN = re.compile(r"[^A-Za-z0-9._-]+")


def generate_token() -> str:
    return secrets.token_urlsafe(32)


def sanitize_filename(filename: str) -> str:
    raw_name = Path(filename or "fichier").name.strip()
    cleaned = SAFE_FILENAME_PATTERN.sub("_", raw_name)
    cleaned = cleaned.strip("._")
    return cleaned[:180] or "fichier"


def get_client_ip(request: Request) -> Optional[str]:
    forwarded_for = request.headers.get("x-forwarded-for")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()
    return request.client.host if request.client else None


def create_admin_token() -> str:
    settings = get_settings()
    serializer = URLSafeTimedSerializer(settings.secret_key)
    return serializer.dumps({"role": "admin"}, salt="cryptobox-admin")


def verify_admin_token(token: str, max_age_seconds: int = 8 * 60 * 60) -> bool:
    settings = get_settings()
    serializer = URLSafeTimedSerializer(settings.secret_key)
    try:
        payload = serializer.loads(token, salt="cryptobox-admin", max_age=max_age_seconds)
    except (BadSignature, SignatureExpired):
        return False
    return payload.get("role") == "admin"


def constant_time_equals(left: str, right: str) -> bool:
    return secrets.compare_digest(left.encode("utf-8"), right.encode("utf-8"))
