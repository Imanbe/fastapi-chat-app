class BaseAppError(Exception):
    """Базовый класс для всех кастомных исключений приложения."""
    pass

# --- Ошибки, связанные с аутентификацией и пользователями ---
class UserAlreadyExistsError(BaseAppError):
    """Выбрасывается, когда пользователь с таким username уже существует."""
    def __init__(self):
        pass

class InvalidCredentialsError(BaseAppError): # Переименовал для консистентности
    """Выбрасывается при неверных учетных данных для входа."""
    pass

class ForbiddenError(BaseAppError):
    """Выбрасывается, когда у пользователя нет прав на выполнение действия."""
    def __init__(self, detail: str = "Действие запрещено"):
        super().__init__(detail)

class BadRequestError(BaseAppError):
    """Выбрасывается для общих ошибок "плохого запроса" (валидация бизнес-логики)."""
    def __init__(self, detail: str = "Некорректный запрос"):
        super().__init__(detail)

class NotFoundError(BaseAppError):
    def __init__(self, resource: str, resource_id: int | str):
        self.resource = resource
        self.resource_id = resource_id
        super().__init__(f"{resource.capitalize()} с id/ключом '{resource_id}' не найден.")


class FiletypeNotAllowedError(BaseAppError):
    """Выбрасывается, когда тип загружаемого файла не разрешен."""
    def __init__(self, allowed_types: list[str]):
        self.allowed_types = allowed_types
        super().__init__(f"Данный тип файла не разрешен. Разрешенные типы: {', '.join(allowed_types)}")

class FileTooLargeError(BaseAppError):
    """Выбрасывается, когда файл превышает максимальный размер."""
    def __init__(self, max_size_mb: int):
        self.max_size_mb = max_size_mb
        super().__init__(f"Файл слишком большой. Максимальный размер - {max_size_mb}MB")