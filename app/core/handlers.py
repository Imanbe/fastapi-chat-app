from fastapi import Request, status
from fastapi.responses import  JSONResponse

import logging

log = logging.getLogger(__name__)

from app.core.exceptions import UserAlreadyExistsError, InvalidCredentialsError, NotFoundError, FiletypeNotAllowedError, \
    FileTooLargeError, ForbiddenError, BadRequestError


async def user_already_exists_handler(request: Request, exc: UserAlreadyExistsError):
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": "Пользователь с таким именем уже существует"}
    )

async def invalid_credentials_handler(request: Request, exc: InvalidCredentialsError):
    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={"detail": "Неверное имя пользователя или пароль"},
        headers={"WWW-Authenticate": "Bearer"},
    )

async def not_found_handler(request: Request, exc: NotFoundError):
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": str(exc)},
    )

async def filetype_not_allowed_handler(request: Request, exc: FiletypeNotAllowedError):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": str(exc)},
    )

async def file_too_large_handler(request: Request, exc: FileTooLargeError):
    return JSONResponse(
        status_code=status.HTTP_413_CONTENT_TOO_LARGE,
        content={"detail": str(exc)},
    )

async def forbidden_error_handler(request: Request, exc: ForbiddenError):
    return JSONResponse(
        status_code=status.HTTP_403_FORBIDDEN,
        content={"detail": str(exc)},
    )

async def bad_request_error_handler(request: Request, exc: BadRequestError):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": str(exc)},
    )

# Обработчик для всех остальных, непредвиденных ошибок
async def generic_exception_handler(request: Request, exc: Exception):
    log.exception(f"An unhandled exception occurred: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Произошла внутренняя ошибка сервера"},
    )