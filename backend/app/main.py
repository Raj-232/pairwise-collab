
from uuid import UUID

from fastapi import APIRouter, Depends, FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.encoders import jsonable_encoder
from fastapi.middleware.cors import CORSMiddleware

from db.database import init_db, async_session as async_session_factory
from routers import autocomplete, rooms
from schemas.room import RoomStateResponse
from services.connection_manager import RoomConnectionManager
from services.room_service import get_room, update_room_state
from utils.config_env import ConfigEnv
from utils.logger import logger

config = ConfigEnv()
logger.info("Settings Loaded: %s", config.model_dump())

app = FastAPI(
    title="pairwise-collab",
    description="Real-time pair programming demo API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

api_router = APIRouter(prefix=config.api_root_path)
api_router.include_router(rooms.router)
api_router.include_router(autocomplete.router)
app.include_router(api_router)

manager = RoomConnectionManager()


@app.on_event("startup")
async def on_startup() -> None:
    await init_db()
    logger.info("Database initialized.")


@app.get("/health", tags=["Health Check"])
async def health_check():
    return {"status": "OK", "message": "Service is healthy."}


@app.websocket("/ws/{room_id}")
async def websocket_endpoint(websocket: WebSocket, room_id: UUID):
    async with async_session_factory() as session:
        room = await get_room(session, room_id)
        if not room:
            await websocket.close(code=1008)
            return

        state = await manager.connect(room_id, websocket, room.code)
        initial_payload = jsonable_encoder(
            RoomStateResponse(
                roomId=room.id,
                code=state.code,
                language=room.language,
                cursorPosition=room.last_cursor_position,
            ).model_dump(by_alias=True)
        )
        initial_payload["type"] = "sync"
        await websocket.send_json(initial_payload)

        try:
            while True:
                payload = await websocket.receive_json()
                code = payload.get("code", "")
                cursor_position = payload.get("cursorPosition")

                logger.info("Received payload: %s", payload)

                await manager.update_state(room_id, code, cursor_position)
                await update_room_state(session, room_id, code, cursor_position)
                await manager.broadcast(
                    room_id,
                    {
                        "type": "update",
                        "code": code,
                        "cursorPosition": cursor_position,
                    },
                    sender=websocket,
                )
        except WebSocketDisconnect:
            await manager.disconnect(room_id, websocket)
        except Exception as exc:  # pragma: no cover - defensive
            logger.exception("WebSocket error for room %s: %s", room_id, exc)
            await manager.disconnect(room_id, websocket)
            await websocket.close(code=1011)
