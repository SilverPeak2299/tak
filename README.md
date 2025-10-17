# Tak Online Playspace

This repository contains a production-ready implementation of an online Tak playspace. The backend is a FastAPI application that exposes a deterministic rules engine, REST lobby, and WebSocket gameplay loop. The frontend is a lightweight Vite + TypeScript client that interacts with the backend for lobby management, live play, and replay viewing.

## Features

- Server-authoritative Tak rules engine supporting board sizes 3–8.
- FastAPI backend with SQLModel persistence and signed seat links.
- WebSocket gameplay channel with move validation, state broadcasts, and resign support.
- Lobby API for creating sessions and listing open games.
- Replay API exposing the move list for completed games.
- Minimal TypeScript UI with lobby, play, and replay pages.
- Docker and docker-compose setup for local development.
- GitHub Actions CI running linting, typing, testing, and frontend builds.

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- `pip` and `npm`

### Backend

```bash
cd backend
pip install .[dev]
export SECRET="dev-secret"
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The Vite dev server proxies API and WebSocket traffic to `http://localhost:8000`.

### Docker Compose

```bash
docker-compose up --build
```

This starts both the backend (Uvicorn) and the Vite development server with live reload enabled.

## Testing

```bash
pytest backend/tests
```

## Project Structure

```
.
├─ backend/            # FastAPI app, Tak rules engine, tests, Alembic
├─ frontend/           # Vite + TypeScript client
├─ docker-compose.yml
└─ .github/workflows/  # CI pipeline
```

## License

MIT
