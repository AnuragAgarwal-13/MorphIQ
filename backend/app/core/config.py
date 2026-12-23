from pathlib import Path
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]
DEMO_USER = "demo_user"


class Settings(BaseSettings):
    APP_NAME: str = "MorphIQ"
    APP_ENV: str = "development"
    DB_MODE: Literal["postgres", "sqlite"] = "postgres"
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: Literal["morphiq_it"] = "morphiq_it"
    DB_USER: str = "morphiq_user"
    DB_PASSWORD: SecretStr = SecretStr("")
    SQLITE_FILE: Path = BASE_DIR / ".morphiq" / "it-demo.sqlite3"

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env", env_file_encoding="utf-8-sig", extra="ignore"
    )


settings = Settings()
