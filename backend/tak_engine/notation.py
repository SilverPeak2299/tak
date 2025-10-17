"""Minimal coordinate notation for the engine."""
from __future__ import annotations

from typing import Tuple

from .errors import InvalidNotation
from .types import Direction, Move, PieceType, PlaceMove, SlideMove

FILES = "abcdefgh"


def coord_to_notation(row: int, col: int) -> str:
    return f"{FILES[col]}{row + 1}"


def notation_to_coord(token: str) -> Tuple[int, int]:
    if len(token) < 2:
        raise InvalidNotation("coordinate token too short")
    file_char = token[0]
    if file_char not in FILES:
        raise InvalidNotation("invalid file")
    try:
        rank = int(token[1:])
    except ValueError as exc:
        raise InvalidNotation("invalid rank") from exc
    row = rank - 1
    col = FILES.index(file_char)
    return row, col


def move_to_notation(move: Move) -> str:
    if isinstance(move, PlaceMove):
        prefix = {PieceType.FLAT: "", PieceType.WALL: "S", PieceType.CAPSTONE: "C"}[move.piece_type]
        return f"{prefix}{coord_to_notation(move.row, move.col)}"
    if isinstance(move, SlideMove):
        direction = {
            Direction.NORTH: "+",
            Direction.SOUTH: "-",
            Direction.EAST: ">",
            Direction.WEST: "<",
        }[move.direction]
        drops = "".join(str(v) for v in move.drops)
        return f"{drops}{coord_to_notation(move.row, move.col)}{direction}"
    raise InvalidNotation("unknown move type")
