from sqlalchemy.util import await_only

from app.crud.message import MessageRepository
from app.schemas.message import MessageCreate, MessageUpdate
from app.models.message import Message
from app.models.user import User as UserModel, User
from app.core.exceptions import BadRequestError, NotFoundError, ForbiddenError


class MessageService:
    def __init__(self, message_repo: MessageRepository):
        self.message_repo = message_repo

    async def create_message(self, message_data: MessageCreate, current_user: UserModel) -> Message:
        """
        Создает новое сообщение с валидацией бизнес-логики.
        """
        # 1. Валидация бизнес-логики: сообщение не должно быть пустым
        if not message_data.text or not message_data.text.strip():
            raise BadRequestError(detail="Сообщение не может быть пустым")

        # 2. Создание сообщения через репозиторий
        # Здесь происходит коммит, если он есть в репозитории
        new_message = await self.message_repo.create(message_data, user_id=current_user.id)

        # 3. Получаем только что созданное сообщение со всеми связанными данными (автор, аватар)
        # Это нужно, чтобы вернуть полный объект для WebSocket broadcast и ответа API.
        full_message = await self.message_repo.get_by_id_with_user(new_message.id)


        # Если get_by_id_with_user вернет None (что маловероятно), можно добавить проверку
        if not full_message:
            # Эта ситуация почти невозможна, но для надежности стоит обработать
            raise Exception("Не удалось получить созданное сообщение")

        return full_message

    async def update_message(self, message_id: int, message_data: MessageUpdate, current_user: UserModel) -> Message:
        db_message = await self.message_repo.get_by_id(message_id)
        if not db_message:
            raise NotFoundError(resource="message", resource_id=message_data.id)
        if db_message.user_id != current_user.id:
            raise ForbiddenError(detail="Вы не можете редактировать чужое сообщение")

        update_message = await self.message_repo.update(db_message, message_data)
        await self.message_repo.session.commit()

        return await self.message_repo.get_by_id_with_user(message_id)

    async def delete_message(self, message_id: int, current_user: UserModel) -> User:
        db_message = await self.message_repo.get_by_id(message_id)
        if not db_message:
            raise NotFoundError(resource="message", resource_id=message_id)

        if db_message.user_id != current_user.id:
            raise ForbiddenError(detail="Вы не можете удалять чужое сообщение")

        await self.message_repo.delete(db_message)
        await self.message_repo.session.commit()