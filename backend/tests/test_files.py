from datetime import timedelta
from pathlib import Path

from sqlalchemy import inspect

from app.config import get_settings
from app.database import SessionLocal, engine
from app.models import EventLog, FileRecord, utc_now


def upload(client, mode="single_link", password=None, content=b"contenu secret"):
    data = {"mode": mode}
    if password:
        data["password"] = password
    return client.post(
        "/api/files/upload",
        data=data,
        files={"file": ("message.txt", content, "text/plain")},
    )


def get_record(token):
    db = SessionLocal()
    try:
        return db.query(FileRecord).filter(FileRecord.token == token).first()
    finally:
        db.close()


def test_database_tables_are_created(client):
    response = client.get("/api/health")
    assert response.status_code == 200

    tables = set(inspect(engine).get_table_names())
    assert {"files", "logs"}.issubset(tables)
    assert get_settings().storage_dir.is_absolute()


def test_upload_without_password_writes_metadata_and_downloads_without_body(client):
    response = upload(client, content=b"hello")
    assert response.status_code == 201
    token = response.json()["token"]

    record = get_record(token)
    assert record is not None
    assert record.mode == "single_link"
    assert record.max_downloads == 1
    assert record.download_count == 0
    assert Path(get_settings().storage_dir / record.stored_filename).exists()

    download = client.post(f"/api/files/{token}/download")
    assert download.status_code == 200
    assert download.content == b"hello"

    record = get_record(token)
    assert record.download_count == 1
    assert record.is_available is False
    assert not Path(get_settings().storage_dir / record.stored_filename).exists()


def test_upload_with_password_and_download_with_good_password(client):
    response = upload(client, mode="password", password="s3cret-pass", content=b"protege")
    assert response.status_code == 201
    token = response.json()["token"]

    record = get_record(token)
    assert record.mode == "password"
    assert record.salt is not None
    assert record.encryption_key is None

    download = client.post(f"/api/files/{token}/download", json={"password": "s3cret-pass"})
    assert download.status_code == 200
    assert download.content == b"protege"


def test_download_with_wrong_password_fails_and_logs_event(client):
    response = upload(client, mode="password", password="s3cret-pass")
    token = response.json()["token"]

    download = client.post(f"/api/files/{token}/download", json={"password": "mauvais"})
    assert download.status_code == 401
    assert "Mot de passe incorrect" in download.json()["detail"]

    db = SessionLocal()
    try:
        log = db.query(EventLog).filter(EventLog.event_type == "DOWNLOAD_FAILED_WRONG_PASSWORD").first()
        assert log is not None
        assert log.token == token
        assert log.success is False
    finally:
        db.close()


def test_expired_link_fails_and_marks_record_unavailable(client):
    response = upload(client)
    token = response.json()["token"]

    db = SessionLocal()
    try:
        record = db.query(FileRecord).filter(FileRecord.token == token).first()
        record.expires_at = utc_now() - timedelta(minutes=1)
        stored_path = Path(get_settings().storage_dir / record.stored_filename)
        db.commit()
    finally:
        db.close()

    download = client.post(f"/api/files/{token}/download", json={})
    assert download.status_code == 410
    assert download.json()["detail"] == "Ce lien a expiré."

    record = get_record(token)
    assert record.is_available is False
    assert not stored_path.exists()


def test_single_link_cannot_be_used_twice(client):
    response = upload(client, content=b"usage unique")
    token = response.json()["token"]

    first = client.post(f"/api/files/{token}/download", json={})
    second = client.post(f"/api/files/{token}/download", json={})

    assert first.status_code == 200
    assert second.status_code == 410
    assert second.json()["detail"] == "Ce lien a déjà été utilisé."


def test_admin_login_and_logs_endpoint(client):
    upload(client)
    login = client.post("/api/admin/login", json={"password": "test-admin-password"})
    assert login.status_code == 200

    logs = client.get("/api/admin/logs", headers={"Authorization": f"Bearer {login.json()['token']}"})
    assert logs.status_code == 200
    event_types = {item["event_type"] for item in logs.json()["logs"]}
    assert "FILE_UPLOADED" in event_types
    assert "ADMIN_LOGIN_SUCCESS" in event_types
