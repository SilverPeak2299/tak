"""Winning condition helpers."""
from __future__ import annotations

from collections import deque
from typing import Optional

from .state import State
from .types import PieceType, Player
from .rules import piece_is_road


def _neighbors(state: State, row: int, col: int):
    size = state.board_size
    for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        r, c = row + dr, col + dc
        if 0 <= r < size and 0 <= c < size:
            yield r, c


def _road_win(state: State, player: Player) -> bool:
    size = state.board_size
    visited = [[False] * size for _ in range(size)]
    queue = deque()

    # Determine start and target edges depending on player orientation
    starts = []
    targets = set()
    if player is Player.A:
        for c in range(size):
            starts.append((0, c))
            targets.add((size - 1, c))
    else:
        for r in range(size):
            starts.append((r, 0))
            targets.add((r, size - 1))

    for r, c in starts:
        stack = state.stack_at(r, c)
        if stack and stack[-1].owner is player and piece_is_road(stack[-1]):
            queue.append((r, c))
            visited[r][c] = True

    while queue:
        r, c = queue.popleft()
        if (r, c) in targets:
            return True
        for nr, nc in _neighbors(state, r, c):
            if visited[nr][nc]:
                continue
            stack = state.stack_at(nr, nc)
            if stack and stack[-1].owner is player and piece_is_road(stack[-1]):
                visited[nr][nc] = True
                queue.append((nr, nc))
    return False


def _flat_counts(state: State):
    flats = {Player.A: 0, Player.B: 0}
    for row, col in state.iter_coords():
        stack = state.stack_at(row, col)
        if not stack:
            continue
        top = stack[-1]
        if top.type == PieceType.FLAT:
            flats[top.owner] += 1
        elif top.type == PieceType.CAPSTONE:
            flats[top.owner] += 1
    return flats


def _board_full(state: State) -> bool:
    for row, col in state.iter_coords():
        if not state.stack_at(row, col):
            return False
    return True


def outcome(state: State) -> Optional[dict]:
    for player in (Player.A, Player.B):
        if _road_win(state, player):
            return {"winner": player.value, "reason": "road"}

    if _board_full(state):
        flats = _flat_counts(state)
        if flats[Player.A] > flats[Player.B]:
            return {"winner": Player.A.value, "reason": "flat"}
        if flats[Player.B] > flats[Player.A]:
            return {"winner": Player.B.value, "reason": "flat"}
        return {"winner": None, "reason": "draw"}

    for player in (Player.A, Player.B):
        supply = state.supply[player]
        if supply.flats > 0 or supply.capstones > 0:
            break
    else:
        flats = _flat_counts(state)
        if flats[Player.A] > flats[Player.B]:
            return {"winner": Player.A.value, "reason": "flat"}
        if flats[Player.B] > flats[Player.A]:
            return {"winner": Player.B.value, "reason": "flat"}
        return {"winner": None, "reason": "draw"}

    return None
