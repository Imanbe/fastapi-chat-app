import os
from typing import List
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent.parent

class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql:asyncpg://testuser:testpassword@localhost:5432/chat_db"

    SECRET_KEY: str = "default_secret_key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_HOURS: int = 2

    FILE_DIR: str = str(BASE_DIR / "media")
    MAX_FILE_SIZE_MB: int = 5
    MAX_FILE_SIZE_BYTES: int = MAX_FILE_SIZE_MB * 1024 * 1024

    ALLOWED_CONTENT_TYPES: List[str] = ['image/jpeg', 'image/png']

    PASSWORD_PATTERN: str = r"^(?=.*\d)(?=.*[a-z])(?=.*[A-Z])(?=.*\W).{8,}$"

    model_config = SettingsConfigDict(
        env_file=os.path.join(BASE_DIR, '.env'),
        extra='ignore'
    )

settings = Settings()

os.makedirs(settings.FILE_DIR, exist_ok=True)
