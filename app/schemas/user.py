from datetime import datetime
from typing import Optional

import re

from app.core.configs import settings
from app.schemas.base import BaseSchema
from pydantic import Field, field_validator, ValidationError


class UserBase(BaseSchema):
    username: str = Field(...)
    avatar_id: Optional[int] = Field(None)
    first_name: Optional[str] = Field(None)
    last_name: Optional[str] = Field(None)
    birthday: Optional[datetime] = Field(None)


class UserCreate(BaseSchema):
    username: str = Field(...)
    password: str = Field(...)

    @field_validator('password')
    def validate_password(cls, value):
        if not re.fullmatch(settings.PASSWORD_PATTERN, value):
            raise ValueError('Пароль не соответствует требованиям безопасности')
        return value


class UserPublic(UserBase):
    id: int
    created_at: datetime
    updated_at: datetime

    avatar_url: Optional[str] = None


class UserUpdate(BaseSchema):
    avatar_id: Optional[int] = Field(None)
    first_name: Optional[str] = Field(None)
    last_name: Optional[str] = Field(None)
    birthday: Optional[datetime] = Field(None)


class UserUpdatePassword(BaseSchema):
    old_password: str = Field(...)
    new_password: str = Field(...)

    @field_validator('new_password')
    def validate_password(cls, value):
        if not re.fullmatch(settings.PASSWORD_PATTERN, value):
            raise ValueError('Пароль не соответствует требованиям безопасности')
        return value

