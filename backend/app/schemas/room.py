from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class RoomResponse(BaseModel):
    roomId: UUID = Field(serialization_alias="roomId")
    language: str
    code: str
    updatedAt: datetime = Field(serialization_alias="updatedAt")


class CreateRoomResponse(BaseModel):
    roomId: UUID = Field(serialization_alias="roomId")


class RoomStateResponse(BaseModel):
    roomId: UUID = Field(serialization_alias="roomId")
    code: str
    language: str
    cursorPosition: Optional[int] = Field(default=None, serialization_alias="cursorPosition")


