from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.file import FileCreate
from app.models.file import File


class FileRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, id: int) -> File:
        return await self.session.get(File, id)

    async def delete(self, id: int) -> File | None:
        db_file = await self.get_by_id(id)
        if not db_file:
            return None
        await self.session.delete(db_file)
        await self.session.flush()
        return db_file

    async def create(self, file: FileCreate) -> File:
        db_file = File(**file.model_dump())
        self.session.add(db_file)
        await self.session.flush()
        await self.session.refresh(db_file)
        return db_file

    async def get_by_filename(self, filename: str, user_id: int) -> File | None:
        stmt = select(File).filter(File.filename == filename,
                                   File.user_id == user_id)
        result = await self.session.execute(stmt)
        db_file = result.scalars().first()
        return db_file


