from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.v1.files import file_router
from app.api.v1.user import user_router
from app.api.v1.message import message_router
from app.api.v1.chat import chat_router
import app.database.database as database

from app.core.logging_config import setup_logging

setup_logging()

from app.core.exceptions import UserAlreadyExistsError, InvalidCredentialsError, NotFoundError, FiletypeNotAllowedError, \
    FileTooLargeError, ForbiddenError, BadRequestError
from app.core.handlers import user_already_exists_handler, invalid_credentials_handler, not_found_handler, \
    generic_exception_handler, filetype_not_allowed_handler, file_too_large_handler, forbidden_error_handler, \
    bad_request_error_handler

from app.core.configs import BASE_DIR
STATIC_DIR = BASE_DIR / "static"
MEDIA_DIR = BASE_DIR / "media"

MEDIA_DIR.mkdir(exist_ok=True)


app = FastAPI(
    title='Local Messenger',
    lifespan=database.lifespan,
    exception_handlers={
        UserAlreadyExistsError: user_already_exists_handler,
        InvalidCredentialsError: invalid_credentials_handler,
        NotFoundError: not_found_handler,
        FiletypeNotAllowedError: filetype_not_allowed_handler,
        FileTooLargeError: file_too_large_handler,
        ForbiddenError: forbidden_error_handler,
        BadRequestError: bad_request_error_handler,
        Exception: generic_exception_handler
    }
)

app.include_router(user_router, prefix='/api/v1/users', tags=['Users'])
app.include_router(message_router, prefix='/api/v1/messages', tags=['Messages'])
app.include_router(file_router, prefix='/api/v1/files', tags=['Files'])
app.include_router(chat_router, prefix='/api/v1/chats', tags=['Chat'])


app.mount('/media', StaticFiles(directory=MEDIA_DIR), name='media')
app.mount('/', StaticFiles(directory=STATIC_DIR, html=True), name='static')