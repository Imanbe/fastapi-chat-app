from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import BadRequestError, NotFoundError
from app.models.message import Message
from app.models.user import User
from app.schemas.message import MessageCreate


class MessageRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, id: int) -> Message:
        return await self.session.get(Message, id)

    async def get_by_id_with_user(self, id: int) -> Message | None:
        stmt = (
            select(Message)
            .options(
                selectinload(Message.user)
                .selectinload(User.avatar)
            )
            .filter(Message.id == id)
        )
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def get_list(
            self, skip: int = 0, limit: int = 100,
            user_id: int | None = None
    ) -> list[Message]:
        stmt = (
            select(Message)
            .options(
                selectinload(Message.user)
                .selectinload(User.avatar)
            )
            .order_by(Message.created_at)
            .offset(skip)
            .limit(limit)
        )
        if user_id:
            stmt = stmt.filter(Message.user_id == user_id)
        messages = await self.session.execute(stmt)
        return messages.scalars().all()

    async def create(self, message: MessageCreate, user_id: int):
        if not message.text or not message.text.strip():
            raise BadRequestError(detail="Сообщение не может быть пустым")
        db_message = Message(**message.model_dump(), user_id=user_id)
        self.session.add(db_message)
        await self.session.flush()
        await self.session.refresh(db_message)
        return db_message

    async def delete(self, id: int) -> Message | None:
        db_message = await self.get_by_id(id)
        if not db_message:
            raise NotFoundError(resource='message', resource_id=id)
        await self.session.delete(db_message)
        await self.session.flush()
        return db_message
