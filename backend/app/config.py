from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    database_url: str = "sqlite:///./cryptobox.db"
    admin_password: str = Field(..., min_length=8)
    secret_key: str = Field(..., min_length=32)
    frontend_url: str = "http://localhost:5173"
    max_file_size_mb: int = Field(default=20, ge=1, le=200)
    token_expiration_hours: int = Field(default=24, ge=1, le=168)
    storage_dir: Path = BASE_DIR / "storage"

    @field_validator("database_url")
    @classmethod
    def normalize_sqlite_database_url(cls, value: str) -> str:
        if value.startswith("sqlite:///") and not value.startswith("sqlite:////"):
            raw_path = value.replace("sqlite:///", "", 1)
            if raw_path != ":memory:":
                db_path = Path(raw_path)
                if not db_path.is_absolute():
                    return f"sqlite:///{(BASE_DIR / db_path).as_posix()}"
        return value

    @field_validator("storage_dir")
    @classmethod
    def normalize_storage_dir(cls, value: Path) -> Path:
        return value if value.is_absolute() else BASE_DIR / value

    @property
    def max_file_size_bytes(self) -> int:
        return self.max_file_size_mb * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()
