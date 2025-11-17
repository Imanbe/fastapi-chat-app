from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from starlette import status

from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, id: int) -> User | None:
        stmt = (
            select(User)
            .options(selectinload(User.avatar))
            .filter(User.id == id)
        )
        user = await self.session.execute(stmt)
        return user.scalars().first()

    async def get_by_username(self, username: str) -> User | None:
        stmt = (
            select(User)
            .options(selectinload(User.avatar))
            .filter(User.username == username)
        )
        user = await self.session.execute(stmt)
        return user.scalars().first()

    async def get_list(self, skip: int = 0, limit: int = 100) -> list[User | None]:
        stmt = (
            select(User)
            .options(selectinload(User.avatar))
            .offset(skip)
            .limit(limit)
            .order_by(User.created_at)
        )
        users = await self.session.execute(stmt)
        return users.scalars().all()

    async def create(self, user: UserCreate) -> User:
        new_user = User(**user.model_dump())
        self.session.add(new_user)
        await self.session.flush()
        await self.session.refresh(new_user)
        return new_user

    async def delete(self, db_user: User) -> None:
        await self.session.delete(db_user)
        await self.session.flush()

    async def update(self, db_user: User, user_update: UserUpdate) -> User:
        updated_data = user_update.model_dump(exclude_unset=True)
        for key, value in updated_data.items():
            setattr(db_user, key, value)
        await self.session.flush()
        await self.session.refresh(db_user)
        return db_user
