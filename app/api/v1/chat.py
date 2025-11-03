from fastapi import (APIRouter, WebSocket, WebSocketDisconnect, Depends, Query)
from starlette import status

from app.crud.user import UserRepository
from app.api.v1.dependencies import get_user_repository

from app.schemas.message import MessageCreate, Message as MessageSchema
from app.core.secret import get_current_user_from_token
from app.services.connect_manager import manager
from app.core.exceptions import BadRequestError
from app.api.v1.dependencies import get_message_service
from app.services.message_service import MessageService

import logging
log = logging.getLogger(__name__)

chat_router = APIRouter()


@chat_router.websocket('/ws')
async def websocket_endpoint(
        websocket: WebSocket,
        token: str = Query(...),
        user_repo: UserRepository = Depends(get_user_repository),
        message_service: MessageService = Depends(get_message_service)
):
    user = await get_current_user_from_token(token=token, user_repo=user_repo)
    if not user:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    log.info(f"User '{user.username}' connected to WebSocket.")
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()

            try:
                message_data = MessageCreate(text=data)
                new_message = await message_service.create_message(message_data, user)
                message_to_broadcast = MessageSchema.model_validate(new_message)
                await manager.broadcast(message_to_broadcast.model_dump_json())
            except BadRequestError as e:
                await websocket.send_json({
                    "error": "Bad Request",
                    "detail": str(e)
                })
            except Exception as e:
                await websocket.send_json({
                    "error": "Server Error",
                    "detail": "Не удалось обработать ваше сообщение."
                })
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        log.info(f"Client {user.username} disconnected.")
    except Exception as e:
        log.exception(f"An unexpected error occurred in websocket for user {user.username}")

