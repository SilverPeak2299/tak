"""Game state representation and helpers."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from .types import Board, Piece, PieceType, Player, Stack


@dataclass(slots=True)
class Supply:
    flats: int
    capstones: int

    def use_flat(self) -> None:
        if self.flats <= 0:
            raise ValueError("no flat stones remaining")
        self.flats -= 1

    def use_capstone(self) -> None:
        if self.capstones <= 0:
            raise ValueError("no capstones remaining")
        self.capstones -= 1

    def clone(self) -> "Supply":
        return Supply(self.flats, self.capstones)


@dataclass(slots=True)
class State:
    board_size: int
    board: Board
    turn: Player = Player.A
    plies: int = 0
    supply: Dict[Player, Supply] = field(default_factory=dict)

    def copy(self) -> "State":
        board_copy: Board = [[list(stack) for stack in row] for row in self.board]
        return State(
            board_size=self.board_size,
            board=board_copy,
            turn=self.turn,
            plies=self.plies,
            supply={player: supply.clone() for player, supply in self.supply.items()},
        )

    def stack_at(self, row: int, col: int) -> Stack:
        return self.board[row][col]

    def top(self, row: int, col: int) -> Piece | None:
        stack = self.stack_at(row, col)
        return stack[-1] if stack else None

    def iter_coords(self) -> List[Tuple[int, int]]:
        return [(r, c) for r in range(self.board_size) for c in range(self.board_size)]

    def serialize(self) -> dict:
        return {
            "board_size": self.board_size,
            "turn": self.turn.value,
            "plies": self.plies,
            "board": [
                [
                    [
                        {"owner": piece.owner.value, "type": piece.type.value}
                        for piece in stack
                    ]
                    for stack in row
                ]
                for row in self.board
            ],
            "supply": {
                player.value: {"flats": supply.flats, "capstones": supply.capstones}
                for player, supply in self.supply.items()
            },
        }

    @classmethod
    def deserialize(cls, data: dict) -> "State":
        board = [
            [
                [
                    Piece(owner=Player(piece["owner"]), type=PieceType(piece["type"]))
                    for piece in stack
                ]
                for stack in row
            ]
            for row in data["board"]
        ]
        supply = {
            Player(player): Supply(**values) for player, values in data["supply"].items()
        }
        return State(
            board_size=data["board_size"],
            board=board,
            turn=Player(data["turn"]),
            plies=data["plies"],
            supply=supply,
        )


def initial_supply(board_size: int) -> Dict[Player, Supply]:
    flat_counts = {
        4: 15,
        5: 21,
        6: 30,
        7: 40,
        8: 50,
    }
    capstone_counts = {
        4: 1,
        5: 1,
        6: 1,
        7: 2,
        8: 2,
    }
    if board_size == 3:
        flat_counts[3] = 10
        capstone_counts[3] = 0
    if board_size not in flat_counts:
        raise ValueError("board size must be between 3 and 8")

    flats = flat_counts[board_size]
    capstones = capstone_counts.get(board_size, 0)
    return {Player.A: Supply(flats, capstones), Player.B: Supply(flats, capstones)}


def initial_state(board_size: int = 5) -> State:
    board: Board = [[[] for _ in range(board_size)] for _ in range(board_size)]
    return State(
        board_size=board_size,
        board=board,
        turn=Player.A,
        plies=0,
        supply=initial_supply(board_size),
    )
