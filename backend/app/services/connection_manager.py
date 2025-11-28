from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import Any, Dict, Optional
from uuid import UUID

from fastapi import WebSocket


@dataclass
class RoomState:
    code: str = ""
    cursor_position: Optional[int] = None
    connections: set[WebSocket] = field(default_factory=set)


class RoomConnectionManager:
    """Tracks room websocket connections and shared state."""

    def __init__(self) -> None:
        self._states: Dict[UUID, RoomState] = {}
        self._locks: Dict[UUID, asyncio.Lock] = {}

    def _get_lock(self, room_id: UUID) -> asyncio.Lock:
        if room_id not in self._locks:
            self._locks[room_id] = asyncio.Lock()
        return self._locks[room_id]

    async def ensure_state(self, room_id: UUID, code: str = "") -> RoomState:
        async with self._get_lock(room_id):
            state = self._states.get(room_id)
            if not state:
                state = RoomState(code=code)
                self._states[room_id] = state
            elif code and not state.code:
                state.code = code
            return state

    async def connect(self, room_id: UUID, websocket: WebSocket, seed_code: str) -> RoomState:
        await websocket.accept()
        state = await self.ensure_state(room_id, seed_code)
        state.connections.add(websocket)
        return state

    async def disconnect(self, room_id: UUID, websocket: WebSocket) -> None:
        async with self._get_lock(room_id):
            state = self._states.get(room_id)
            if not state:
                return
            state.connections.discard(websocket)
            if not state.connections:
                # clean up empty rooms
                self._states.pop(room_id, None)
                self._locks.pop(room_id, None)

    async def broadcast(
        self,
        room_id: UUID,
        payload: Dict[str, Any],
        sender: Optional[WebSocket] = None,
    ) -> None:
        state = self._states.get(room_id)
        if not state:
            return

        disconnected: list[WebSocket] = []
        for connection in state.connections:
            if sender is not None and connection == sender:
                continue
            try:
                await connection.send_json(payload)
            except RuntimeError:
                disconnected.append(connection)

        if disconnected:
            async with self._get_lock(room_id):
                for conn in disconnected:
                    state.connections.discard(conn)

    async def update_state(
        self, room_id: UUID, code: str, cursor_position: Optional[int]
    ) -> None:
        async with self._get_lock(room_id):
            state = self._states.get(room_id)
            if not state:
                state = RoomState()
                self._states[room_id] = state
            state.code = code
            state.cursor_position = cursor_position


