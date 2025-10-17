"""Persistence helpers bridging the engine and SQLModel."""
from __future__ import annotations

from datetime import datetime, timedelta
from typing import Iterable, List, Optional
from uuid import UUID

from sqlmodel import select

from tak_engine import State, apply_move, initial_state

from .db import session_scope
from .models import Game, Move as MoveModel, Snapshot
from .schemas import MoveDTO


def create_game(board_size: int, ttl_minutes: Optional[int]) -> Game:
    expires_at = None
    if ttl_minutes:
        expires_at = datetime.utcnow() + timedelta(minutes=ttl_minutes)
    game = Game(board_size=board_size, expires_at=expires_at)
    state = initial_state(board_size)
    with session_scope() as session:
        session.add(game)
        session.add(
            Snapshot(game_id=game.id, ply=0, state=state.serialize())
        )
        session.commit()
    return game


def load_state(game_id: UUID) -> State:
    with session_scope() as session:
        statement = select(Snapshot).where(Snapshot.game_id == game_id).order_by(Snapshot.ply.desc())
        snapshot = session.exec(statement).first()
        if snapshot is None:
            raise LookupError("game not found")
        return State.deserialize(snapshot.state)


def record_move(game_id: UUID, ply: int, move_dto: MoveDTO, state: State) -> None:
    with session_scope() as session:
        session.add(
            MoveModel(game_id=game_id, ply=ply, move=move_dto.model_dump())
        )
        session.add(
            Snapshot(game_id=game_id, ply=ply, state=state.serialize())
        )
        session.commit()


def list_moves(game_id: UUID) -> List[MoveDTO]:
    with session_scope() as session:
        statement = select(MoveModel).where(MoveModel.game_id == game_id).order_by(MoveModel.ply.asc())
        rows = session.exec(statement).all()
        return [MoveDTO.model_validate(row.move) for row in rows]


def update_game_status(game_id: UUID, status: str, winner: Optional[str]) -> None:
    with session_scope() as session:
        game = session.get(Game, game_id)
        if not game:
            return
        game.status = status
        game.winner = winner
        session.add(game)
        session.commit()
