import os
import uuid
from fastapi import UploadFile, HTTPException, status

from app.core.configs import settings
from app.core.exceptions import FiletypeNotAllowedError, FileTooLargeError
from app.crud.file import FileRepository
from app.schemas.file import FileCreate
from app.models.file import File as FileModel
from app.models.user import User as UserModel

import logging
log = logging.getLogger(__name__)

class FileService:
    def __init__(self, file_repo: FileRepository):
        self.file_repo = file_repo

    async def save_uploaded_file(self, file: UploadFile, current_user: UserModel) -> FileModel:
        """
        Основной метод сервиса: валидирует, сохраняет на диск и создает запись в БД.
        """
        # 1. Валидация
        if file.content_type not in settings.ALLOWED_CONTENT_TYPES:
            raise FiletypeNotAllowedError(allowed_types=settings.ALLOWED_CONTENT_TYPES)

        # 2. Генерация пути
        file_extension = file.filename.split('.')[-1]
        unique_filename = f"{uuid.uuid4()}.{file_extension}"
        file_path = os.path.join(settings.FILE_DIR, unique_filename)

        # 3. Сохранение на диск с проверкой размера
        real_file_size = 0
        try:
            with open(file_path, 'wb') as buffer:
                while chunk := await file.read(8192):
                    real_file_size += len(chunk)
                    if real_file_size > settings.MAX_FILE_SIZE_BYTES:
                        # Важно! Закрываем файл перед удалением в Windows
                        buffer.close()
                        os.remove(file_path)
                        raise FileTooLargeError(max_size_mb=settings.MAX_FILE_SIZE_MB)
                    buffer.write(chunk)
        except Exception:
            log.exception(f"Failed to save uploaded file {file.filename}")
            if os.path.exists(file_path):
                os.remove(file_path)
            # Перехватываем и пробрасываем ошибку выше, чтобы эндпоинт мог ее обработать
            raise
        finally:
            await file.close()

        # 4. Создание записи в БД через репозиторий
        file_schema = FileCreate(
            filename=file.filename,
            file_path=file_path,
            content_type=file.content_type,
            user_id=current_user.id,
            file_size_bytes=real_file_size
        )
        db_file = await self.file_repo.create(file_schema)


        return db_file
