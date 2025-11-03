from datetime import datetime
from typing import Optional

from pydantic import Field

from app.schemas.base import BaseSchema


class MessageBase(BaseSchema):
    text: Optional[str] = Field(None)


class MessageCreate(MessageBase):
    pass


class UserInMessage(BaseSchema):
    id: int
    username: str
    avatar_url: Optional[str] = None


class Message(MessageBase):
    id: int
    created_at: datetime
    updated_at: datetime

    user: UserInMessage
