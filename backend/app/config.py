from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration, sourced from environment variables."""

    database_url: str = "sqlite:///./accessride.db"
    redis_url: str = "redis://localhost:6379/0"
    jwt_secret: str = "development-only-secret"
    jwt_algorithm: str = "HS256"
    demo_mode: bool = True
    model_path: str | None = None
    alert_cooldown_seconds: int = 120

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()

