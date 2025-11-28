from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel.ext.asyncio.session import AsyncSession

from db.database import get_session
from models.room import Room
from schemas.room import CreateRoomResponse, RoomResponse
from services.room_service import create_room, get_room

router = APIRouter(prefix="/rooms", tags=["Rooms"])


@router.post("", response_model=CreateRoomResponse, status_code=status.HTTP_201_CREATED)
async def create_room_endpoint(
    session: AsyncSession = Depends(get_session),
) -> CreateRoomResponse:
    room = await create_room(session)
    return CreateRoomResponse(roomId=room.id)


@router.get("/{room_id}", response_model=RoomResponse)
async def get_room_endpoint(
    room_id: UUID, session: AsyncSession = Depends(get_session)
) -> RoomResponse:
    room = await get_room(session, room_id)
    if not room:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found")
    return RoomResponse(
        roomId=room.id,
        language=room.language,
        code=room.code,
        updatedAt=room.updated_at,
    )


