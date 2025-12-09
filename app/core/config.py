from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings


BASE_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(BASE_DIR / ".env")


class RedisSettings(BaseSettings):
    """
    Настройки Redis
    """
    host: str = Field(alias="REDIS_HOST", default="localhost")
    port: int = Field(alias="REDIS_PORT", default=6379)
    db: int = Field(alias="REDIS_DB", default=0)
    ttl_seconds: int | None = Field(
        alias="REDIS_TTL_SECONDS",
        default=None,
    )


class Settings(BaseSettings):
    """
    Глобальные настройки приложения.
    При необходимости сюда же можно добавить:
    database: DBSettings, auth: AuthSettings и т.д.
    """
    redis: RedisSettings = Field(default_factory=RedisSettings)


@lru_cache
def get_settings() -> Settings:
    """Возвращает синглтон настроек приложения."""
    return Settings()


settings = get_settings()
