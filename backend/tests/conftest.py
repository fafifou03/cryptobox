import os
import shutil
import tempfile
from pathlib import Path


TEST_ROOT = Path(tempfile.gettempdir()) / "cryptobox-tests"
TEST_ROOT.mkdir(parents=True, exist_ok=True)

os.environ["DATABASE_URL"] = f"sqlite:///{(TEST_ROOT / 'test.db').as_posix()}"
os.environ["ADMIN_PASSWORD"] = "test-admin-password"
os.environ["SECRET_KEY"] = "test-secret-key-with-at-least-thirty-two-characters"
os.environ["FRONTEND_URL"] = "http://testserver"
os.environ["MAX_FILE_SIZE_MB"] = "20"
os.environ["TOKEN_EXPIRATION_HOURS"] = "24"
os.environ["STORAGE_DIR"] = str(TEST_ROOT / "storage")

import pytest
from fastapi.testclient import TestClient

from app.config import get_settings
from app.database import Base, engine
from app.main import app


@pytest.fixture(autouse=True)
def clean_database_and_storage():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    storage_dir = get_settings().storage_dir
    if storage_dir.exists():
        shutil.rmtree(storage_dir)
    storage_dir.mkdir(parents=True, exist_ok=True)

    yield


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client
