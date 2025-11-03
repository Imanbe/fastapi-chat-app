from app.schemas.base import BaseSchema


class FileBase(BaseSchema):
    user_id: int
    filename: str
    content_type: str | None
    file_path: str
    file_size_bytes: int


class FileCreate(FileBase):
    pass


class FileOut(BaseSchema):
    id: int
    filename: str
    content_type: str | None
    file_size_mb: float
    file_url: str
