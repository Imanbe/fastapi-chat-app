from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.user import UserRepository
from app.crud.file import FileRepository
from app.crud.message import MessageRepository
from app.database.database import get_db_session
from app.services.message_service import MessageService


def get_user_repository(
        db: AsyncSession = Depends(get_db_session)
) -> UserRepository:
    return UserRepository(db)

def get_message_repository(
    db: AsyncSession = Depends(get_db_session)
) -> MessageRepository:
    return MessageRepository(db)

def get_file_repository(
    db: AsyncSession = Depends(get_db_session)
) -> FileRepository:
    return FileRepository(db)

def get_message_service(
        message_repo: MessageRepository = Depends(get_message_repository)
) -> MessageService:
    return MessageService(message_repo)