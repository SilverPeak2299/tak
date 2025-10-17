from __future__ import annotations

from urllib.parse import urlparse, parse_qs

from fastapi.testclient import TestClient


def _extract_token(url: str) -> str | None:
    parsed = urlparse(url)
    params = parse_qs(parsed.query)
    tokens = params.get("token")
    return tokens[0] if tokens else None


def test_create_session_and_play_move(client: TestClient):
    response = client.post("/api/session/new", json={"boardSize": 5})
    response.raise_for_status()
    data = response.json()
    game_id = data["gameId"]
    token_a = _extract_token(data["playerAUrl"])
    token_b = _extract_token(data["playerBUrl"])

    with client.websocket_connect(f"/ws/{game_id}?seat=A&token={token_a}") as ws_a:
        first_message = ws_a.receive_json()
        assert first_message["type"] == "state"
        ws_a.receive_json()  # joined broadcast

        with client.websocket_connect(f"/ws/{game_id}?seat=B&token={token_b}") as ws_b:
            ws_b.receive_json()
            ws_b.receive_json()

            ws_a.send_json(
                {
                    "type": "move",
                    "move": {
                        "type": "place",
                        "row": 0,
                        "col": 0,
                        "pieceType": "flat",
                    },
                }
            )
            update_a = ws_a.receive_json()
            update_b = ws_b.receive_json()
            assert update_a["type"] == "state"
            assert update_b["type"] == "state"
