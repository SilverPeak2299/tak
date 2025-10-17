"""Database models using SQLModel."""
from __future__ import annotations

from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4

from sqlmodel import Field, SQLModel


class Game(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True, index=True)
    board_size: int
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)
    status: str = Field(default="active", index=True)
    winner: Optional[str] = None
    expires_at: Optional[datetime] = None


class Move(SQLModel, table=True):
    game_id: UUID = Field(primary_key=True, foreign_key="game.id")
    ply: int = Field(primary_key=True)
    move: dict
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Snapshot(SQLModel, table=True):
    game_id: UUID = Field(primary_key=True, foreign_key="game.id")
    ply: int = Field(primary_key=True)
    state: dict
    created_at: datetime = Field(default_factory=datetime.utcnow)
