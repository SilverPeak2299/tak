"""Session link minting and verification."""
from __future__ import annotations

import base64
import hmac
import os
from hashlib import sha256
from typing import Literal
from uuid import UUID

from .config import get_settings


Seat = Literal["A", "B", "S"]


def _sign(message: str) -> str:
    secret = get_settings().secret.encode()
    digest = hmac.new(secret, message.encode(), sha256).digest()
    return base64.urlsafe_b64encode(digest).decode().rstrip("=")[:22]


def build_token(game_id: UUID, seat: Seat) -> str:
    payload = f"{game_id}|{seat}"
    return _sign(payload)


def verify_token(game_id: UUID, seat: Seat, token: str | None) -> bool:
    if seat == "S":
        return token is None
    if not token:
        return False
    expected = build_token(game_id, seat)
    return hmac.compare_digest(expected, token)


def build_urls(game_id: UUID, base_url: str) -> dict:
    player_a_token = build_token(game_id, "A")
    player_b_token = build_token(game_id, "B")
    player_a_url = f"{base_url}/play/{game_id}?seat=A&token={player_a_token}"
    player_b_url = f"{base_url}/play/{game_id}?seat=B&token={player_b_token}"
    spectator_url = f"{base_url}/play/{game_id}?seat=S"
    share_url = f"{base_url}/replay/{game_id}"
    return {
        "player_a_url": player_a_url,
        "player_b_url": player_b_url,
        "spectator_url": spectator_url,
        "share_url": share_url,
    }
