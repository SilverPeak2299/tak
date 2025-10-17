"""Lobby REST endpoints."""
from __future__ import annotations

from typing import List
from uuid import UUID

from fastapi import APIRouter, Request
from sqlmodel import select

from . import persistence
from .db import session_scope
from .models import Game
from .schemas import CreateSessionRequest, MoveDTO, SessionLinks
from .session_links import build_urls

router = APIRouter(prefix="/api")


@router.post("/session/new", response_model=SessionLinks)
def create_session(payload: CreateSessionRequest, request: Request) -> SessionLinks:
    game = persistence.create_game(payload.boardSize, payload.ttlMinutes)
    base_url = str(request.base_url).rstrip("/")
    links = build_urls(game.id, base_url)
    return SessionLinks(
        gameId=game.id,
        playerAUrl=links["player_a_url"],
        playerBUrl=links["player_b_url"],
        spectatorUrl=links["spectator_url"],
        shareUrl=links["share_url"],
    )


@router.get("/lobby/open")
def open_games() -> List[dict]:
    with session_scope() as session:
        statement = select(Game).where(Game.status == "active").order_by(Game.created_at.desc()).limit(20)
        games = session.exec(statement).all()
        return [
            {
                "id": game.id,
                "boardSize": game.board_size,
                "createdAt": game.created_at.isoformat() + "Z",
            }
            for game in games
        ]


@router.get("/game/{game_id}/moves")
def get_moves(game_id: UUID) -> List[MoveDTO]:
    return persistence.list_moves(game_id)
