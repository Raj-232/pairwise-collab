from datetime import datetime
from typing import Optional
from uuid import UUID

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from models.room import Room


async def create_room(session: AsyncSession, language: str = "python") -> Room:
    room = Room(language=language)
    session.add(room)
    await session.commit()
    await session.refresh(room)
    return room


async def get_room(session: AsyncSession, room_id: UUID) -> Optional[Room]:
    statement = select(Room).where(Room.id == room_id)
    result = await session.exec(statement)
    return result.one_or_none()


async def update_room_state(
    session: AsyncSession, room_id: UUID, code: str, cursor_position: Optional[int]
) -> Optional[Room]:
    room = await get_room(session, room_id)
    if not room:
        return None

    room.code = code
    room.last_cursor_position = cursor_position
    room.updated_at = datetime.utcnow()

    session.add(room)
    await session.commit()
    await session.refresh(room)
    return room


