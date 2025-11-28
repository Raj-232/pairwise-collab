## Pair Programming Prototype

A lightweight full-stack prototype that demonstrates a collaborative coding room. Two participants can join the same room, edit Python code simultaneously via WebSockets, and receive mocked AI autocomplete hints after brief typing pauses. The backend is built with FastAPI/WebSockets + SQLModel (Postgres/SQLite), while the frontend uses React, TypeScript, Redux Toolkit, and Vite.

### Features
- Create or join rooms via REST (`POST /api/v1/rooms`) with state persisted in Postgres (SQLite fallback for local dev).
- Real-time code sharing through a `RoomConnectionManager` that fan-outs WebSocket updates.
- Mocked AI autocomplete endpoint (`POST /api/v1/autocomplete`) with a simple heuristic response surfaced in the UI after 600 ms of inactivity.
- Shareable invite links, copy-to-clipboard helpers, and Redux-managed UI state for predictable behavior.

---

## Backend (FastAPI)

### Requirements
- Python 3.11+
- Optional: Postgres 16 (Docker compose spins one up automatically)

### Environment
Create `backend/.env` (the defaults are in `utils/config_env.py`):
```
DATABASE_URL=sqlite+aiosqlite:///./pair_programming.db
ALLOWED_ORIGINS='['http://localhost:3000']'
API_ROOT_PATH=/api/v1
```
For local-only development you can omit the file to fall back to SQLite (`sqlite+aiosqlite:///./pair_programming.db`).

### Install & Run
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --app-dir app
```
The API will sit on `http://localhost:8000`. REST endpoints live under `/api/v1/*`; WebSockets connect at `ws://localhost:8000/ws/{roomId}`.

---

## Frontend (React + TS + Redux)

### Install & Run
```bash
cd ui
npm install
npm run dev -- --host
```

Configure env vars in `ui/.env` if desired:
```
VITE_API_BASE_URL=http://localhost:8000/api/v1
VITE_WS_BASE_URL=ws://localhost:8000/ws
```

### Build
```bash
npm run build
```
Artifacts land in `ui/dist`.

---

## Docker Compose

To spin up Postgres + backend + UI together:
```bash
docker compose up --build
```
- Backend exposed on `localhost:8000`
- Frontend on `localhost:3000`
- Postgres on `localhost:5432` (user `pair_user`, password `pair_pass`, db `pair_programming`)

---

## Architecture Notes
- **Routers & Services**: REST endpoints live under `app/routers/*`, while persistence/Realtime helpers sit in `app/services/*`.
- **Persistence**: `models.room.Room` captures room metadata, code state, cursor, timestamps. SQLModel runs against Postgres asynchronously.
- **Realtime**: `RoomConnectionManager` tracks live WebSocket peers per room, seeds the editor with DB state, and performs last-write-wins broadcasting.
- **Autocomplete**: A mocked service (`services/autocomplete_service.py`) inspects the current line and emits deterministic scaffolding, keeping the integration boundary intact for future upgrades.
- **Frontend state**: Redux Toolkit slice (`src/store/editorSlice.ts`) drives the UI, ensuring connection status, code, and suggestions remain in sync across components.

---

## Next Steps / Future Improvements
- Swap the mocked autocomplete service with a hosted LLM or on-prem model with streaming suggestions.
- Add optimistic cursor/selection indicators and granular operation-based diffing (e.g., OT or CRDT) to reduce conflicts.
- Introduce persistence for user presence, recent files, and add authentication.
- Build automated tests (unit + integration) for routers, services, and the React components.
- Deploy via CI/CD (e.g., GitHub Actions) with tagged images and managed infrastructure (Fly.io, Railway, etc.).


