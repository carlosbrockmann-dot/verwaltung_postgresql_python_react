from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


def _env_file() -> str:
    """Wählt .env.development oder .env.production anhand von APP_ENV."""
    import os

    base = Path(__file__).resolve().parent.parent
    env_name = os.getenv("APP_ENV", "development")
    candidate = base / f".env.{env_name}"
    if candidate.exists():
        return str(candidate)
    fallback = base / ".env"
    return str(fallback if fallback.exists() else candidate)


class Settings(BaseSettings):
    app_env: str = "development"
    database_url: str
    mongodb_url: str = "mongodb://localhost:27017"
    mongodb_db: str = "verwaltung_events"
    cors_origins: str = "http://localhost:5173"

    model_config = SettingsConfigDict(
        env_file=_env_file(),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
