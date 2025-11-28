from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4

from sqlmodel import Field, SQLModel


class Room(SQLModel, table=True):
    """Database model representing a collaborative room."""

    id: UUID = Field(default_factory=uuid4, primary_key=True, index=True)
    language: str = Field(default="python", max_length=32)
    code: str = Field(default="", sa_column_kwargs={"nullable": False})
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    last_cursor_position: Optional[int] = Field(default=None, nullable=True)


