from __future__ import annotations

import pytest

from tak_engine import (
    Direction,
    PieceType,
    PlaceMove,
    SlideMove,
    apply_move,
    initial_state,
    legal_moves,
    outcome,
)


def test_initial_placements_available():
    state = initial_state(5)
    moves = legal_moves(state)
    placements = [m for m in moves if isinstance(m, PlaceMove)]
    assert placements
    assert any(m.piece_type == PieceType.FLAT for m in placements)


def test_apply_flattening_wall():
    state = initial_state(5)
    # Place a wall for player A, then switch to player B placing capstone and flattening
    state = apply_move(state, PlaceMove("place", 0, 0, PieceType.WALL))
    state = apply_move(state, PlaceMove("place", 0, 1, PieceType.FLAT))
    state = apply_move(state, PlaceMove("place", 1, 0, PieceType.CAPSTONE))
    move = SlideMove("slide", 1, 0, Direction.NORTH, (1,))
    state = apply_move(state, move)
    top = state.stack_at(0, 0)[-1]
    assert top.type == PieceType.CAPSTONE


def test_road_outcome_detection():
    state = initial_state(3)
    state = apply_move(state, PlaceMove("place", 0, 0, PieceType.FLAT))
    state = apply_move(state, PlaceMove("place", 1, 0, PieceType.FLAT))
    state = apply_move(state, PlaceMove("place", 0, 1, PieceType.FLAT))
    state = apply_move(state, PlaceMove("place", 1, 1, PieceType.FLAT))
    state = apply_move(state, PlaceMove("place", 0, 2, PieceType.FLAT))
    result = outcome(state)
    assert result and result["winner"] == "A" and result["reason"] == "road"
