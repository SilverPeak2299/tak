"""Functions to apply moves to game state."""
from __future__ import annotations

from .errors import IllegalMove
from .state import State
from .types import Move, Piece, PieceType, PlaceMove, Player, SlideMove
from . import rules


def _apply_place(state: State, move: PlaceMove) -> None:
    rules.ensure_placement_allowed(state, move)
    supply = state.supply[state.turn]
    if move.piece_type == PieceType.CAPSTONE:
        supply.use_capstone()
    else:
        supply.use_flat()
    piece_type = move.piece_type
    piece = Piece(owner=state.turn, type=piece_type)
    state.stack_at(move.row, move.col).append(piece)


def _apply_slide(state: State, move: SlideMove) -> None:
    path = rules.ensure_legal_slide(state, move)
    stack = state.stack_at(move.row, move.col)
    total = sum(move.drops)
    carried = list(stack[-total:])
    del stack[-total:]
    idx = 0
    for r, c, chunk in path:
        drop = len(chunk)
        pieces = carried[idx : idx + drop]
        idx += drop
        target_stack = state.stack_at(r, c)
        if target_stack and target_stack[-1].type == PieceType.WALL and pieces[-1].type == PieceType.CAPSTONE:
            # flatten the wall into a flat stone owned by its controller
            target_stack[-1] = Piece(owner=target_stack[-1].owner, type=PieceType.FLAT)
        target_stack.extend(pieces)


def apply_move(state: State, move: Move) -> State:
    new_state = state.copy()
    if isinstance(move, PlaceMove):
        _apply_place(new_state, move)
    elif isinstance(move, SlideMove):
        _apply_slide(new_state, move)
    else:
        raise IllegalMove("unknown move type")

    new_state.plies += 1
    new_state.turn = new_state.turn.opponent()
    return new_state
