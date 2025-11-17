from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.util import await_only
from starlette import status

from app.crud.message import MessageRepository
from app.schemas.message import Message as MessageSchema, MessageCreate, MessageUpdate

from app.models.user import User as UserModel

from app.core.secret import get_current_user
from app.api.v1.dependencies import get_message_repository, get_message_service
from app.services.message_service import MessageService

message_router = APIRouter()


@message_router.get('/', response_model=list[MessageSchema])
async def handle_get_message(
        skip: int = Query(0, ge=0),
        limit: int = Query(100, ge=1, le=1000),
        user_id: Optional[int] = Query(None, ge=1),
        message_repo: MessageRepository = Depends(get_message_repository),
        current_user: UserModel = Depends(get_current_user)
):
    messages = await message_repo.get_list(skip, limit, user_id)
    return messages


@message_router.put('/{message_id}', response_model=MessageSchema)
async def handle_update_message(
        message_id: int,
        message_update: MessageUpdate,
        message_service: MessageService = Depends(get_message_service),
        current_user: UserModel = Depends(get_current_user)
):
    return await message_service.update_message(message_id, message_update, current_user)



@message_router.post('/', response_model=MessageSchema)
async def handle_message_create(
        message: MessageCreate,
        message_service: MessageService = Depends(get_message_service),
        current_user: UserModel = Depends(get_current_user)
):
    return await message_service.create_message(message, current_user)


@message_router.delete('/{message_id}', status_code=status.HTTP_204_NO_CONTENT)
async def handle_message_delete(
        message_id: int,
        current_user: UserModel = Depends(get_current_user),
        message_service: MessageService = Depends(get_message_service)
):
    await message_service.delete_message(message_id, current_user)
    return