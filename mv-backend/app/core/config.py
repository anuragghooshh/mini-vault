from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):

    APP_NAME: str = "MiniVault"

    STORAGE_DIR: Path = BASE_DIR / "storage"

    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10 MB

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()

settings.STORAGE_DIR.mkdir(
    parents=True,
    exist_ok=True
)