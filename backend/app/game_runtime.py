"""In-memory runtime state for active games."""
from __future__ import annotations

import asyncio
from datetime import datetime
from typing import Dict
from uuid import UUID

from fastapi import WebSocket

from tak_engine import State, apply_move, outcome

from . import persistence
from .schemas import EventMessage, MoveDTO, SnapshotDTO


class Room:
    def __init__(self, game_id: UUID):
        self.game_id = game_id
        self.state: State = persistence.load_state(game_id)
        self.lock = asyncio.Lock()
        self.connections: Dict[WebSocket, str] = {}

    async def add_connection(self, websocket: WebSocket, seat: str) -> SnapshotDTO:
        async with self.lock:
            self.connections[websocket] = seat
            return SnapshotDTO(
                ply=self.state.plies,
                state=self.state.serialize(),
                createdAt=datetime.utcnow(),
            )

    async def remove_connection(self, websocket: WebSocket) -> None:
        async with self.lock:
            self.connections.pop(websocket, None)

    async def broadcast(self, message: dict) -> None:
        # send without holding the room lock to avoid deadlocks
        targets = list(self.connections.keys())
        for ws in targets:
            try:
                await ws.send_json(message)
            except RuntimeError:
                pass

    async def apply_move(self, seat: str, move_dto: MoveDTO) -> tuple[SnapshotDTO, EventMessage]:
        async with self.lock:
            move = move_dto.to_move()
            new_state = apply_move(self.state, move)
            snapshot = SnapshotDTO(
                ply=new_state.plies,
                state=new_state.serialize(),
                createdAt=datetime.utcnow(),
            )
            persistence.record_move(self.game_id, new_state.plies, move_dto, new_state)
            self.state = new_state
            message = EventMessage(type="move", seat=seat, ply=new_state.plies)
            end = outcome(self.state)
            if end and end.get("winner"):
                persistence.update_game_status(
                    self.game_id, status="finished", winner=end["winner"]
                )
            return snapshot, message

    async def build_state_snapshot(self) -> SnapshotDTO:
        async with self.lock:
            return SnapshotDTO(
                ply=self.state.plies,
                state=self.state.serialize(),
                createdAt=datetime.utcnow(),
            )


class GameRuntime:
    def __init__(self):
        self.rooms: Dict[UUID, Room] = {}
        self.lock = asyncio.Lock()

    async def get_room(self, game_id: UUID) -> Room:
        async with self.lock:
            room = self.rooms.get(game_id)
            if room is None:
                room = Room(game_id)
                self.rooms[game_id] = room
            return room


runtime = GameRuntime()
