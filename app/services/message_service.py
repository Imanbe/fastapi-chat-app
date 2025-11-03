from app.crud.message import MessageRepository
from app.schemas.message import MessageCreate
from app.models.message import Message
from app.models.user import User as UserModel
from app.core.exceptions import BadRequestError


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