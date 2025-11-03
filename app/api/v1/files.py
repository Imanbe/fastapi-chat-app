import os
from fastapi import APIRouter, Depends, UploadFile

from app.crud.file import FileRepository
from app.models.user import User as UserModel
from app.schemas.file import FileOut
from app.core.secret import get_current_user
from app.services.file_service import FileService
from app.api.v1.dependencies import get_file_repository

file_router = APIRouter()


def get_file_service(
        file_repo: FileRepository = Depends(get_file_repository)
) -> FileService:
    return FileService(file_repo=file_repo)


@file_router.post('/upload', response_model=FileOut)
async def handle_upload_file(
        file: UploadFile,
        current_user: UserModel = Depends(get_current_user),
        file_service: FileService = Depends(get_file_service)
):
    db_file = await file_service.save_uploaded_file(file, current_user)
    unique_filename = os.path.basename(db_file.file_path)
    file_url = f"/media/{unique_filename}"

    # 3. Возвращаем ответ
    return FileOut(
        id=db_file.id,
        filename=db_file.filename,
        content_type=db_file.content_type,
        file_size_mb=round(db_file.file_size_bytes / (1024*1024), 2),
        file_url=file_url,
    )
