from fastapi import APIRouter, Depends, Query, status
from fastapi.security import OAuth2PasswordRequestForm

from app.crud.user import UserRepository
from app.schemas.token import Token
from app.schemas.user import UserPublic, UserCreate, UserUpdatePassword, UserUpdate
from app.models.user import User as UserModel

from app.api.v1.dependencies import get_user_repository
from app.core.secret import get_current_user
from app.services.auth_service import AuthService

user_router = APIRouter()


def get_auth_service(
        user_repo: UserRepository = Depends(get_user_repository)
) -> AuthService:
    return AuthService(user_repo=user_repo)


@user_router.post('/register', response_model=UserPublic, status_code=status.HTTP_201_CREATED)
async def handle_user_register(
        user: UserCreate,
        auth_service: AuthService = Depends(get_auth_service)
):
    new_user = await auth_service.register_user(user)
    return new_user


@user_router.post('/login', response_model=Token)
async def handle_user_login(
        form_data: OAuth2PasswordRequestForm = Depends(),
        auth_service: AuthService = Depends(get_auth_service)
):
    access_token = await auth_service.login_user(form_data)
    return {'access_token': access_token, 'token_type': 'bearer'}


@user_router.put('/me/password', response_model=Token)
async def handle_update_password(
        upd_passw: UserUpdatePassword,
        current_user: UserModel = Depends(get_current_user),
        auth_service: AuthService = Depends(get_auth_service),
):
    access_token = await auth_service.update_password(upd_passw, current_user)
    return {'access_token': access_token, 'token_type': 'bearer'}


@user_router.get('/me', response_model=UserPublic)
async def handle_get_user_me(current_user: UserModel = Depends(get_current_user)):
    return current_user


@user_router.put('/me', response_model=UserPublic)
async def handle_update_user_me(
        upd_profile: UserUpdate,
        auth_service: AuthService = Depends(get_auth_service),
        current_user: UserModel = Depends(get_current_user)
):
    upd_user = await auth_service.update_profile(upd_profile=upd_profile, db_user=current_user)
    return upd_user

@user_router.delete('/me', status_code=status.HTTP_204_NO_CONTENT)
async def handle_user_delete(
        current_user: UserModel = Depends(get_current_user),
        auth_service: AuthService = Depends(get_auth_service),
):
    await auth_service.delete_user(current_user)
    return


@user_router.get('/get', response_model=list[UserPublic])
async def handle_get_users(
        skip: int = Query(0, ge=0),
        limit: int = Query(100, ge=1, le=1000),
        user_repo: UserRepository = Depends(get_user_repository),
        current_user: UserModel = Depends(get_current_user)
):
    users = await user_repo.get_list(skip, limit)
    return users
