import secrets
from datetime import timedelta
from urllib.parse import quote

from cryptography.exceptions import InvalidTag
from fastapi import APIRouter, Body, Depends, File, Form, HTTPException, Request, UploadFile, status
from fastapi.responses import Response
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.models import FileRecord, utc_now
from app.services.crypto_service import (
    decrypt_with_password,
    decrypt_with_random_key,
    encrypt_with_password,
    encrypt_with_random_key,
)
from app.services.file_service import (
    has_reached_download_limit,
    is_expired,
    is_publicly_available,
    read_encrypted_file,
    remove_stored_file,
    store_encrypted_file,
)
from app.services.log_service import log_event
from app.utils.security import generate_token, get_client_ip, sanitize_filename


router = APIRouter(prefix="/api/files", tags=["files"])

VALID_MODES = {"single_link", "password"}


class DownloadPayload(BaseModel):
    password: str | None = None


def get_file_or_404(db: Session, token: str) -> FileRecord:
    record = db.query(FileRecord).filter(FileRecord.token == token).first()
    if record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lien de téléchargement introuvable.")
    return record


def build_public_file_info(record: FileRecord) -> dict:
    message = None
    available = is_publicly_available(record)

    if is_expired(record):
        message = "Ce lien a expiré."
    elif has_reached_download_limit(record):
        message = "Ce lien a déjà été utilisé."
    elif not record.is_available:
        message = "Ce fichier n'est plus disponible."
    elif not available:
        message = "Le fichier chiffré est introuvable."

    return {
        "original_filename": record.original_filename,
        "mode": record.mode,
        "expires_at": record.expires_at.isoformat(),
        "requires_password": record.mode == "password",
        "available": available,
        "message": message,
    }


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_file(
    request: Request,
    file: UploadFile = File(...),
    mode: str = Form(...),
    password: str | None = Form(default=None),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    mode = mode.strip()

    if mode not in VALID_MODES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Mode de chiffrement invalide.")

    if mode == "password" and not password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Un mot de passe est requis pour ce mode.")

    content = await file.read(settings.max_file_size_bytes + 1)
    if len(content) > settings.max_file_size_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Le fichier dépasse la limite de {settings.max_file_size_mb} MB.",
        )

    original_filename = sanitize_filename(file.filename or "fichier")
    token = generate_token()
    while db.query(FileRecord).filter(FileRecord.token == token).first() is not None:
        token = generate_token()

    encrypted = encrypt_with_password(content, password) if mode == "password" else encrypt_with_random_key(content)
    stored_filename = f"{secrets.token_urlsafe(24)}.bin"

    try:
        store_encrypted_file(stored_filename, encrypted.ciphertext)
        record = FileRecord(
            token=token,
            original_filename=original_filename,
            stored_filename=stored_filename,
            mode=mode,
            encryption_key=encrypted.encryption_key,
            salt=encrypted.salt,
            nonce=encrypted.nonce,
            created_at=utc_now(),
            expires_at=utc_now() + timedelta(hours=settings.token_expiration_hours),
            download_count=0,
            max_downloads=1 if mode == "single_link" else None,
            uploaded_ip=get_client_ip(request),
            file_size=len(content),
            is_available=True,
        )
        db.add(record)
        db.commit()
        db.refresh(record)
    except Exception:
        db.rollback()
        remove_stored_file(stored_filename)
        raise

    log_event(
        db,
        "FILE_UPLOADED",
        request=request,
        token=token,
        filename=original_filename,
        success=True,
        message="Fichier chiffré et lien généré.",
    )

    return {
        "token": token,
        "download_url": f"{settings.frontend_url.rstrip('/')}/download/{token}",
        "expires_at": record.expires_at.isoformat(),
        "mode": mode,
    }


@router.get("/{token}")
def get_file_info(token: str, db: Session = Depends(get_db)):
    record = get_file_or_404(db, token)
    if is_expired(record) and record.is_available:
        record.is_available = False
        remove_stored_file(record.stored_filename)
        db.commit()
        db.refresh(record)
    return build_public_file_info(record)


@router.post("/{token}/download")
def download_file(
    token: str,
    request: Request,
    payload: DownloadPayload = Body(default_factory=DownloadPayload),
    db: Session = Depends(get_db),
):
    record = db.query(FileRecord).filter(FileRecord.token == token).first()
    if record is None:
        log_event(
            db,
            "DOWNLOAD_FAILED_INVALID_TOKEN",
            request=request,
            token=token,
            success=False,
            message="Tentative de téléchargement avec un token inconnu.",
        )
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lien de téléchargement introuvable.")

    if is_expired(record):
        record.is_available = False
        remove_stored_file(record.stored_filename)
        db.commit()
        log_event(
            db,
            "DOWNLOAD_FAILED_EXPIRED",
            request=request,
            token=token,
            filename=record.original_filename,
            success=False,
            message="Téléchargement refusé : lien expiré.",
        )
        raise HTTPException(status_code=status.HTTP_410_GONE, detail="Ce lien a expiré.")

    if has_reached_download_limit(record) or not record.is_available:
        log_event(
            db,
            "DOWNLOAD_FAILED_ALREADY_USED",
            request=request,
            token=token,
            filename=record.original_filename,
            success=False,
            message="Téléchargement refusé : lien déjà utilisé.",
        )
        raise HTTPException(status_code=status.HTTP_410_GONE, detail="Ce lien a déjà été utilisé.")

    try:
        ciphertext = read_encrypted_file(record.stored_filename)
    except FileNotFoundError:
        record.is_available = False
        db.commit()
        log_event(
            db,
            "DOWNLOAD_FAILED_INVALID_TOKEN",
            request=request,
            token=token,
            filename=record.original_filename,
            success=False,
            message="Fichier chiffré introuvable sur le serveur.",
        )
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Fichier introuvable.")

    try:
        if record.mode == "password":
            if not payload.password or record.salt is None:
                raise InvalidTag()
            plaintext = decrypt_with_password(ciphertext, record.nonce, record.salt, payload.password)
        else:
            if record.encryption_key is None:
                raise InvalidTag()
            plaintext = decrypt_with_random_key(ciphertext, record.nonce, record.encryption_key)
    except InvalidTag:
        log_event(
            db,
            "DOWNLOAD_FAILED_WRONG_PASSWORD",
            request=request,
            token=token,
            filename=record.original_filename,
            success=False,
            message="Mot de passe incorrect ou fichier impossible à déchiffrer.",
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Mot de passe incorrect ou fichier impossible à déchiffrer.",
        )

    record.download_count += 1
    if record.max_downloads is not None and record.download_count >= record.max_downloads:
        record.is_available = False
        remove_stored_file(record.stored_filename)
    db.commit()

    log_event(
        db,
        "FILE_DOWNLOADED",
        request=request,
        token=token,
        filename=record.original_filename,
        success=True,
        message="Fichier déchiffré et téléchargé.",
    )

    headers = {
        "Content-Disposition": f"attachment; filename*=UTF-8''{quote(record.original_filename)}",
        "X-CryptoBox-Filename": quote(record.original_filename),
    }
    return Response(content=plaintext, media_type="application/octet-stream", headers=headers)
