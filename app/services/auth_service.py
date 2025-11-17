from fastapi.security import OAuth2PasswordRequestForm

from app.crud.user import UserRepository
from app.schemas.user import UserCreate, UserUpdatePassword, UserUpdate
from app.models.user import User

from app.core.secret import get_password_hash, verify_password, create_access_token
from app.core.exceptions import UserAlreadyExistsError, InvalidCredentialsError

import logging
log = logging.getLogger(__name__)


class AuthService:
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo

    async def register_user(self, user_data: UserCreate) -> User:
        existing_user = await self.user_repo.get_by_username(user_data.username)
        log.warning('User already exists: %s', user_data.username)
        if existing_user:
            raise UserAlreadyExistsError()

        hashed_password = get_password_hash(user_data.password)
        user_data_for_db = user_data.model_copy(update={'password': hashed_password})
        new_user = await self.user_repo.create(user_data_for_db)

        log.info(f"New user registered: {new_user.username} (ID: {new_user.id})")
        return new_user

    async def login_user(self, form_data: OAuth2PasswordRequestForm) -> str:
        db_user = await self.user_repo.get_by_username(form_data.username)
        if not db_user or not verify_password(form_data.password, db_user.password):
            log.warning(f"Failed login attempt for username '{form_data.username}'")
            raise InvalidCredentialsError()
        access_token = create_access_token(
            data={'sub': db_user.username, 'user_id': db_user.id}
        )
        return access_token

    async def delete_user(self, user: User) -> None:
        await self.user_repo.delete(user)
        await self.user_repo.session.commit()

    async def update_password(self, upd_passw: UserUpdatePassword, db_user: User):
        if not verify_password(upd_passw.old_password, db_user.password):
            raise InvalidCredentialsError()
        hashed_password = get_password_hash(upd_passw.new_password)
        db_user.password = hashed_password
        access_token = create_access_token(
            data={'sub': db_user.username, 'user_id': db_user.id}
        )
        return access_token

    async def update_profile(self, upd_profile: UserUpdate, db_user: User):
        user_update_db = UserUpdate(**upd_profile.model_dump())
        updated_user = await self.user_repo.update(db_user, user_update_db)
        return updated_user
