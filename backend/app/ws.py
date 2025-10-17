"""WebSocket handlers for Tak gameplay."""
from __future__ import annotations

from typing import Literal
from uuid import UUID

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from .game_runtime import runtime
from .schemas import ErrorMessage, EventMessage, MoveDTO
from .session_links import Seat, verify_token
from . import persistence

router = APIRouter()


@router.websocket("/ws/{game_id}")
async def websocket_endpoint(websocket: WebSocket, game_id: UUID):
    await websocket.accept()
    seat = websocket.query_params.get("seat", "S")
    token = websocket.query_params.get("token")
    if seat not in ("A", "B", "S"):
        await websocket.send_json(ErrorMessage(code="seat_invalid", message="seat must be A, B, or S").model_dump())
        await websocket.close()
        return
    if not verify_token(game_id, seat, token):
        await websocket.send_json(ErrorMessage(code="token_invalid", message="invalid token").model_dump())
        await websocket.close()
        return

    room = await runtime.get_room(game_id)
    snapshot = await room.add_connection(websocket, seat)
    await websocket.send_json({"type": "state", "snapshot": snapshot.model_dump()})
    await room.broadcast({"type": "event", "event": EventMessage(type="joined", seat=seat).model_dump()})

    try:
        while True:
            payload = await websocket.receive_json()
            event_type = payload.get("type")
            if event_type == "request_state":
                snapshot = await room.build_state_snapshot()
                await websocket.send_json({"type": "state", "snapshot": snapshot.model_dump()})
            elif event_type == "move":
                try:
                    move_dto = MoveDTO.model_validate(payload["move"])
                except Exception as exc:
                    await websocket.send_json(
                        ErrorMessage(code="invalid_move", message=str(exc)).model_dump()
                    )
                    continue
                try:
                    snapshot, event = await room.apply_move(seat, move_dto)
                except Exception as exc:  # noqa: BLE001
                    await websocket.send_json(
                        ErrorMessage(code="illegal_move", message=str(exc)).model_dump()
                    )
                    continue
                await room.broadcast({"type": "state", "snapshot": snapshot.model_dump()})
                await room.broadcast({"type": "event", "event": event.model_dump()})
            elif event_type == "resign":
                persistence.update_game_status(game_id, status="resigned", winner="B" if seat == "A" else "A")
                await room.broadcast(
                    {
                        "type": "event",
                        "event": EventMessage(type="resign", seat=seat).model_dump(),
                    }
                )
            else:
                await websocket.send_json(
                    ErrorMessage(code="unknown", message="unknown event type").model_dump()
                )
    except WebSocketDisconnect:
        await room.remove_connection(websocket)
    finally:
        await room.remove_connection(websocket)
