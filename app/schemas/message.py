from datetime import datetime
from typing import Optional

from pydantic import Field

from app.schemas.base import BaseSchema


class MessageBase(BaseSchema):
    text: str = Field()


class MessageCreate(MessageBase):
    pass


class MessageUpdate(BaseSchema):
    text: str


class UserInMessage(BaseSchema):
    id: int
    username: str
    avatar_url: Optional[str] = None


class Message(MessageBase):
    id: int
    created_at: datetime
    updated_at: datetime

    user: UserInMessage
