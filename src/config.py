from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings, read from environment variables (case-insensitive)."""

    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_database: str = "fastapi-template"


@lru_cache
def get_settings() -> Settings:
    return Settings()
