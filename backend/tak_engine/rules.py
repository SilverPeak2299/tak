"""Move generation and validation helpers."""
from __future__ import annotations

from typing import Iterable, List, Tuple

from .errors import IllegalMove
from .state import State
from .types import Direction, Move, Piece, PieceType, PlaceMove, Player, SlideMove, in_bounds


def piece_is_road(piece: Piece) -> bool:
    return piece.type in (PieceType.FLAT, PieceType.CAPSTONE)


def generate_drop_patterns(total: int, distance: int) -> Iterable[Tuple[int, ...]]:
    if distance == 1:
        yield (total,)
        return
    for first in range(1, total - (distance - 1) + 1):
        for rest in generate_drop_patterns(total - first, distance - 1):
            yield (first,) + rest


def _max_steps(state: State, row: int, col: int, direction: Direction) -> int:
    steps = 0
    r, c = row, col
    dr, dc = direction.delta
    while True:
        r += dr
        c += dc
        if not in_bounds(state.board_size, r, c):
            break
        steps += 1
        if steps >= state.board_size:
            break
    return steps


def _validate_slide(state: State, move: SlideMove) -> List[Tuple[int, int, Tuple[int, ...]]]:
    stack = state.stack_at(move.row, move.col)
    if not stack:
        raise IllegalMove("cannot slide from empty square")
    if stack[-1].owner is not state.turn:
        raise IllegalMove("top piece is not controlled by current player")

    total = sum(move.drops)
    if total <= 0:
        raise IllegalMove("must move at least one piece")
    if total > len(stack):
        raise IllegalMove("cannot move more pieces than are in the stack")
    if total > state.board_size:
        raise IllegalMove("cannot move more than board size pieces")
    if move.distance == 0:
        raise IllegalMove("distance must be at least one")
    if move.distance > _max_steps(state, move.row, move.col, move.direction):
        raise IllegalMove("slide exceeds board bounds")

    r, c = move.row, move.col
    dr, dc = move.direction.delta
    pieces = stack[-total:]
    idx = 0
    path: List[Tuple[int, int, Tuple[int, ...]]] = []
    for step in range(move.distance):
        r += dr
        c += dc
        drop = move.drops[step]
        if drop <= 0:
            raise IllegalMove("must drop at least one piece per square")
        if idx + drop > len(pieces):
            raise IllegalMove("dropping more pieces than carried")
        chunk = tuple(pieces[idx : idx + drop])
        idx += drop
        target_stack = state.stack_at(r, c)
        target_top = target_stack[-1] if target_stack else None
        is_last = step == move.distance - 1
        if not is_last and target_top and target_top.type in (PieceType.WALL, PieceType.CAPSTONE):
            raise IllegalMove("standing or capstone blocks intermediate square")
        if is_last and target_top:
            if target_top.type == PieceType.CAPSTONE:
                raise IllegalMove("capstone cannot be covered")
            if target_top.type == PieceType.WALL:
                # must flatten with a single capstone drop
                if chunk[-1].type != PieceType.CAPSTONE or len(chunk) != 1:
                    raise IllegalMove("must flatten wall with single capstone")
        path.append((r, c, chunk))

    if idx != len(pieces):
        raise IllegalMove("unused pieces remaining after drops")
    return path


def legal_moves(state: State) -> List[Move]:
    moves: List[Move] = []
    current = state.turn
    supply = state.supply[current]

    for row, col in state.iter_coords():
        stack = state.stack_at(row, col)
        if not stack:
            if supply.flats > 0:
                moves.append(PlaceMove("place", row, col, PieceType.FLAT))
                moves.append(PlaceMove("place", row, col, PieceType.WALL))
            if supply.capstones > 0:
                moves.append(PlaceMove("place", row, col, PieceType.CAPSTONE))
        elif stack[-1].owner is current:
            max_carry = min(len(stack), state.board_size)
            for direction in Direction:
                max_steps = _max_steps(state, row, col, direction)
                for distance in range(1, max_steps + 1):
                    for total in range(1, min(max_carry, state.board_size) + 1):
                        if total < distance:
                            continue
                        for drops in generate_drop_patterns(total, distance):
                            move = SlideMove("slide", row, col, direction, drops)
                            try:
                                _validate_slide(state, move)
                            except IllegalMove:
                                continue
                            moves.append(move)
    return moves


def ensure_legal_slide(state: State, move: SlideMove) -> List[Tuple[int, int, Tuple[int, ...]]]:
    return _validate_slide(state, move)


def ensure_placement_allowed(state: State, move: PlaceMove) -> None:
    stack = state.stack_at(move.row, move.col)
    if stack:
        raise IllegalMove("cannot place on occupied square")
    supply = state.supply[state.turn]
    if move.piece_type == PieceType.CAPSTONE:
        if supply.capstones <= 0:
            raise IllegalMove("no capstones remaining")
    else:
        if supply.flats <= 0:
            raise IllegalMove("no flats remaining")
