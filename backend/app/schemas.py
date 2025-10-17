"""Pydantic schemas for API and socket payloads."""
from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional
from uuid import UUID

from pydantic import BaseModel, Field

from tak_engine import Direction, Move, PieceType, PlaceMove, SlideMove


class CreateSessionRequest(BaseModel):
    boardSize: int = Field(5, ge=3, le=8)
    ttlMinutes: Optional[int] = Field(None, ge=5, le=1440)


class SessionLinks(BaseModel):
    gameId: UUID
    playerAUrl: str
    playerBUrl: str
    spectatorUrl: str
    shareUrl: str


class SnapshotDTO(BaseModel):
    ply: int
    state: dict
    createdAt: datetime


class MoveDTO(BaseModel):
    type: Literal["place", "slide"]
    row: int
    col: int
    pieceType: Optional[PieceType] = None
    direction: Optional[str] = None
    drops: Optional[list[int]] = None

    def to_move(self) -> Move:
        if self.type == "place":
            if self.pieceType is None:
                raise ValueError("pieceType required for placement")
            return PlaceMove("place", self.row, self.col, self.pieceType)
        if self.type == "slide":
            if not self.direction or self.drops is None:
                raise ValueError("direction and drops required for slide")
            direction_map = {
                "north": Direction.NORTH,
                "south": Direction.SOUTH,
                "east": Direction.EAST,
                "west": Direction.WEST,
            }
            direction = direction_map[self.direction.lower()]
            return SlideMove("slide", self.row, self.col, direction, tuple(self.drops))
        raise ValueError("unknown move type")


class MoveRecord(BaseModel):
    ply: int
    move: MoveDTO
    createdAt: datetime


class StateEvent(BaseModel):
    snapshot: SnapshotDTO


class EventMessage(BaseModel):
    type: Literal["joined", "move", "resign"]
    seat: Literal["A", "B", "S"]
    ply: Optional[int] = None


class ErrorMessage(BaseModel):
    code: str
    message: str
