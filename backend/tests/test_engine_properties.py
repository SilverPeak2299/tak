from __future__ import annotations

import itertools

import pytest

from tak_engine import apply_move, initial_state, legal_moves


@pytest.mark.parametrize("board_size", [3, 4, 5])
def test_legal_moves_apply_without_exception(board_size: int):
    state = initial_state(board_size)
    # Try first few legal moves
    for move in itertools.islice(legal_moves(state), 5):
        apply_move(state, move)
