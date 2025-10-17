"""FastAPI application factory."""
from __future__ import annotations

from fastapi import FastAPI

from .db import init_db
from .middleware import add_middleware
from . import lobby, ws


def create_app() -> FastAPI:
    app = FastAPI(title="Tak Online")
    add_middleware(app)

    @app.on_event("startup")
    async def _startup() -> None:  # pragma: no cover - exercised in integration tests
        init_db()

    @app.get("/health")
    async def health() -> dict:
        return {"ok": True}

    app.include_router(lobby.router)
    app.include_router(ws.router)
    return app


app = create_app()
