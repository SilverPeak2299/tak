# tak

You are GitHub Copilot Templater. Generate a production-ready repo for an online playspace of the abstract game “Tak” with NO user accounts. Players join via session links only. Use Python for server + rules engine. Keep the core deterministic and server-authoritative.

# High-Level Goals
- Server generates a game session with three links: Player A, Player B, Spectator.
- No authentication; link possession = access. Links are unguessable and minimally signed.
- Real-time play via WebSockets; backend validates all moves via a pure Python rules engine.
- Minimal, clean web UI (vanilla TS + Vite or small Svelte app) consuming the Python backend.
- Persistence with SQLite (SQLModel) for moves + snapshots (toggleable to in-memory for dev).
- Solid tests (pytest) for rules and socket flow. Dockerfile + GitHub Actions CI.

# Stack
- Backend: Python 3.11+, FastAPI, Uvicorn, Starlette WebSockets, Pydantic v2, SQLModel, Alembic
- Engine: Pure Python package (no I/O), fully tested.
- Realtime: WebSockets (server authoritative). Optional Redis pub/sub is stubbed but not required.
- Frontend: Vite + TypeScript + minimal UI (vanilla TS or Svelte). Keep it tiny.
- Tooling: ruff + black + mypy, pytest + coverage
- CI: GitHub Actions (lint → typecheck → test → build), Docker build

# Repo Layout
```
.
├─ backend/
│  ├─ tak_engine/                 # Pure rules engine
│  │  ├─ __init__.py
│  │  ├─ types.py                 # enums, dataclasses for Piece, Move, Player, BoardSize, etc.
│  │  ├─ state.py                 # State model + clone/serde
│  │  ├─ rules.py                 # legal move generation + validation (placement, carry, capstone)
│  │  ├─ apply_move.py            # apply_move(state, move) -> new_state | raises RuleError
│  │  ├─ win.py                   # road detection, flat win, tie/terminal
│  │  ├─ notation.py              # optional: simple SAN-like strings for replays
│  │  └─ errors.py                # RuleError, IllegalMove, etc.
│  ├─ app/
│  │  ├─ __init__.py
│  │  ├─ config.py                # ENV (SECRET, CORS, DB_URL) validated via pydantic
│  │  ├─ db.py                    # SQLModel engine + Alembic integration
│  │  ├─ models.py                # SQLModel tables: Game, Move, Snapshot
│  │  ├─ schemas.py               # Pydantic models for DTOs (CreateSession, SnapshotDTO, MoveDTO)
│  │  ├─ session_links.py         # link minting/verification (UUID + HMAC signature)
│  │  ├─ lobby.py                 # REST: POST /api/session/new, GET /api/lobby/open
│  │  ├─ ws.py                    # /ws/{game_id} websocket events + room lifecycle
│  │  ├─ game_runtime.py          # in-memory room state, rate limiting, reconciliation
│  │  ├─ persistence.py           # save/load moves + snapshots, reconstruct state
│  │  ├─ middleware.py            # CORS, simple per-IP rate limit
│  │  └─ main.py                  # FastAPI app factory, routes, lifespan
│  ├─ tests/
│  │  ├─ test_engine_rules.py
│  │  ├─ test_engine_properties.py
│  │  ├─ test_ws_flow.py          # create -> join via links -> move -> broadcast -> persist
│  │  └─ conftest.py
│  ├─ alembic/                    # migrations (000_init, 001_indexes)
│  ├─ pyproject.toml
│  └─ Dockerfile
├─ frontend/
│  ├─ index.html
│  ├─ src/
│  │  ├─ main.ts                  # router (lobby, play, replay)
│  │  ├─ api.ts                   # fetch helpers for /api/session/new, /api/lobby/open
│  │  ├─ ws.ts                    # socket wrapper (auto-reconnect, backoff)
│  │  ├─ ui/
│  │  │  ├─ Board.ts              # SVG grid + stacks, drag/carry hinting
│  │  │  ├─ MoveLog.ts
│  │  │  ├─ Toolbar.ts            # copy links, resign, local replay
│  │  │  └─ Toast.ts
│  │  └─ pages/
│  │     ├─ Lobby.ts
│  │     ├─ Play.ts               # consumes player token link
│  │     └─ Replay.ts
│  ├─ vite.config.ts
│  ├─ tsconfig.json
│  └─ package.json
├─ .github/workflows/ci.yml
├─ docker-compose.yml             # dev: backend + frontend (proxy) + hot reload
├─ README.md
└─ LICENSE
```

# Session Links (no auth)
- Creating a session returns:
  - `player_a_url`: `/play/{game_id}?seat=A&token={signed_token}`
  - `player_b_url`: `/play/{game_id}?seat=B&token={signed_token}`
  - `spectator_url`: `/play/{game_id}?seat=S`
- Token scheme:
  - Token: `base64url(HMAC_SHA256(game_id|seat, SECRET))[:22]`
  - Verify on socket connect: must match seat; spectators have no token.
  - Optional `expires_at` embedded via base64 payload; verify on use.
- Security notes:
  - 128-bit `game_id` (uuid4) + signed token is sufficient to avoid guessing.
  - Rate-limit `session/new`, `join`, and `move` events.

# API & Events
REST:
- `POST /api/session/new`
  - body: `{boardSize: 5|6, ttlMinutes?: number}`
  - returns: `{gameId, playerAUrl, playerBUrl, spectatorUrl, shareUrl}`
- `GET /api/lobby/open` (optional; returns a narrow list of open games)
- `GET /health` → `{ok:true, time, version}`

WebSocket: `/ws/{game_id}`
- Client payloads (JSON, validated):
  - `"join"` `{ seat: "A"|"B"|"S", token?: string }`
  - `"move"` `{ ply: number, move: MoveDTO }`  # server validates via engine
  - `"resign"` `{}`
  - `"request_state"` `{}`
- Server → room broadcasts:
  - `"state"` `{ snapshot: SnapshotDTO }`       # authoritative full state
  - `"event"` `{ type: "joined"|"move"|"resign" }`
  - `"error"` `{ code, message }`

# Engine Requirements
Support 5×5 by default, allow 4–8. Implement:
- Placement (flat, wall/standing, capstone; capstone count conforms to size).
- Movement: pick top n from stack you control; orthogonal path, drop ≥1 per cell; capstone can flatten a wall at destination.
- Road win: orthogonal contiguous path of flats/capstones with ownership, walls block.
- Flat win: on full board or piece exhaustion without road — most flats on top wins.
APIs:
- `initial_state(board_size=5) -> State`
- `legal_moves(state) -> list[Move]`
- `apply_move(state, move) -> State` (raises `RuleError` on illegal)
- `outcome(state) -> {"winner": "A"|"B", "reason": "road"|"flat"} | None`
- `serialize(state) -> str`, `deserialize(s: str) -> State`

# Persistence
SQLModel tables:
- `Game(id uuid pk, board_size int, created_at ts, status text, winner text null, expires_at ts)`
- `Move(game_id uuid fk, ply int, move json, created_at ts, primary key (game_id, ply))`
- `Snapshot(game_id uuid fk, ply int, state json, created_at ts)`
Indices for `(status)`, `(game_id, ply)`. Alembic migrations included.

# Frontend Flow
- Landing (/): form to create session (board size, TTL) → shows three URLs with copy buttons.
- Play (/play/:gameId): reads `seat` and `token` from query; connects WebSocket.
- Board UI:
  - Draw grid + stacks, show counts, highlight legal drops when dragging.
  - On move attempt: optimistic preview; send `"move"`; reconcile with `"state"`.
- Replay (/replay/:gameId): fetch moves, scrub through timeline.

# Testing
- `pytest` for engine: edge cases (carry splits, capstone flattening, road detection, no diagonal roads).
- Property tests: any `m in legal_moves(state)` → `apply_move` doesn’t raise; illegal moves do.
- WebSocket integration: end-to-end flow with two test clients.
- Coverage target: engine ≥90%.

# Dev & Deploy
- `docker-compose up --build` starts backend (Uvicorn reload) + frontend (Vite dev).
- Production Dockerfile for backend; frontend built to static and served behind backend at `/`.
- Env:
  - `SECRET`, `DATABASE_URL=sqlite:///./tak.db`
  - `CORS_ORIGINS` (comma-separated), `PORT`
- CI: run ruff, mypy, pytest, then docker build.

# Acceptance Criteria
- `docker-compose up` → open `/` → create session → get three links.
- Two browsers joining A and B can play legal moves; illegal moves are rejected with a toast.
- Refresh resyncs from server snapshot; moves persisted; replay works.
- Links are unguessable; tokens validate seat; spectators can watch without a token.

Generate all files with real code (no pseudocode). Keep UI simple but clean and accessible. Prioritize deterministic server logic and robust tests.
