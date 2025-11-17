from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from starlette import status

from app.core.exceptions import BadRequestError, NotFoundError
from app.models.message import Message
from app.models.user import User
from app.schemas.message import MessageCreate, MessageUpdate


class MessageRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, id: int) -> Message | None:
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
    ) -> list[Message | None]:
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
        db_message = Message(**message.model_dump(), user_id=user_id)
        self.session.add(db_message)
        await self.session.flush()
        await self.session.refresh(db_message)
        return db_message

    async def update(self, db_message: Message, message_data: MessageUpdate) -> Message:
        update_data = message_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_message, key, value)

        await self.session.flush()
        await self.session.refresh(db_message)
        return db_message


    async def delete(self, db_message: Message) -> None:
        await self.session.delete(db_message)
        await self.session.flush()