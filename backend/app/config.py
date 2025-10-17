"""Application configuration."""
from __future__ import annotations

from functools import lru_cache
from typing import List

from pydantic import BaseSettings, Field, AnyHttpUrl


class Settings(BaseSettings):
    secret: str = Field(..., alias="SECRET")
    database_url: str = Field("sqlite:///./tak.db", alias="DATABASE_URL")
    cors_origins: List[AnyHttpUrl] | None = Field(None, alias="CORS_ORIGINS")
    port: int = Field(8000, alias="PORT")

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
