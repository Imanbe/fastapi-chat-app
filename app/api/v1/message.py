from typing import Optional

from fastapi import APIRouter, Depends, Query

from app.crud.message import MessageRepository
from app.schemas.message import Message as MessageSchema, MessageCreate

from app.models.user import User as UserModel

from app.core.secret import get_current_user
from app.api.v1.dependencies import get_message_repository

message_router = APIRouter()


@message_router.post('/create', response_model=MessageSchema)
async def handle_message_create(
        message: MessageCreate,
        message_repo: MessageRepository = Depends(get_message_repository),
        current_user: UserModel = Depends(get_current_user)
):
    new_message = await message_repo.create(message, user_id=current_user.id)
    return new_message


@message_router.get('/get', response_model=list[MessageSchema])
async def handle_get_message(
        skip: int = Query(0, ge=0),
        limit: int = Query(100, ge=1, le=1000),
        user_id: Optional[int] = Query(None, ge=1),
        message_repo: MessageRepository = Depends(get_message_repository),
        current_user: UserModel = Depends(get_current_user)
):
    messages = await message_repo.get_list(skip, limit, user_id)
    return messages
