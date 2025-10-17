"""Core type definitions for the Tak rules engine."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import List, Literal, Sequence, Tuple


class Player(str, Enum):
    """Players in a game of Tak."""

    A = "A"
    B = "B"

    def opponent(self) -> "Player":
        return Player.B if self is Player.A else Player.A


class PieceType(str, Enum):
    """Types of Tak pieces."""

    FLAT = "flat"
    WALL = "wall"
    CAPSTONE = "capstone"


class Direction(Enum):
    """Cardinal directions."""

    NORTH = (0, -1)
    SOUTH = (0, 1)
    EAST = (1, 0)
    WEST = (-1, 0)

    @property
    def delta(self) -> Tuple[int, int]:
        return self.value


@dataclass(slots=True, frozen=True)
class Piece:
    owner: Player
    type: PieceType


@dataclass(slots=True, frozen=True)
class PlaceMove:
    type: Literal["place"]
    row: int
    col: int
    piece_type: PieceType


@dataclass(slots=True, frozen=True)
class SlideMove:
    type: Literal["slide"]
    row: int
    col: int
    direction: Direction
    drops: Tuple[int, ...]

    @property
    def distance(self) -> int:
        return len(self.drops)


Move = PlaceMove | SlideMove
Stack = List[Piece]
Board = List[List[Stack]]


def in_bounds(size: int, row: int, col: int) -> bool:
    return 0 <= row < size and 0 <= col < size


Coordinate = Tuple[int, int]
Path = Sequence[Coordinate]
