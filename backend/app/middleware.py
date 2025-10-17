"""Application middleware utilities."""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings


def add_middleware(app: FastAPI) -> None:
    settings = get_settings()
    origins = [str(origin) for origin in settings.cors_origins] if settings.cors_origins else ["*"]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
