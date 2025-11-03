import pytest
from fastapi.testclient import TestClient


# ------------------- Тесты на регистрацию -------------------

@pytest.mark.anyio
async def test_register_user_success(client: TestClient):
    """
    Тест на успешную регистрацию нового пользователя.
    Ожидаем статус 201 и возврат данных пользователя без пароля.
    """
    response = client.post(
        "/api/v1/users/register",
        json={"username": "testuser", "password": "testpassword"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "testuser"
    assert "id" in data
    assert "password" not in data


@pytest.mark.anyio
async def test_register_user_already_exists(client: TestClient):
    """
    Тест на ошибку при регистрации пользователя с уже существующим именем.
    Ожидаем статус 409.
    """
    # Шаг 1: Создаем пользователя. Этот пользователь будет существовать
    # только в рамках этого теста благодаря изолированной транзакции.
    client.post(
        "/api/v1/users/register",
        json={"username": "existinguser", "password": "testpassword"},
    )

    # Шаг 2: Пытаемся создать его еще раз
    response = client.post(
        "/api/v1/users/register",
        json={"username": "existinguser", "password": "anotherpassword"},
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Пользователь с таким именем уже существует"


# ------------------- Тесты на логин -------------------

@pytest.mark.anyio
async def test_login_success(client: TestClient):
    """
    Тест на успешный вход существующего пользователя.
    Ожидаем статус 200 и получение access_token.
    """
    # Шаг 1: Создаем пользователя, чтобы было кем логиниться
    client.post(
        "/api/v1/users/register",
        json={"username": "loginuser", "password": "loginpassword"},
    )

    # Шаг 2: Пытаемся залогиниться с правильными данными
    login_data = {"username": "loginuser", "password": "loginpassword"}
    response = client.post(
        "/api/v1/users/login",
        data=login_data,  # Используем data для form-encoded данных
    )

    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.anyio
async def test_login_wrong_password(client: TestClient):
    """
    Тест на ошибку при входе с неверным паролем.
    Ожидаем статус 401.
    """
    # Шаг 1: Создаем пользователя
    client.post(
        "/api/v1/users/register",
        json={"username": "wrongpassuser", "password": "correctpassword"},
    )

    # Шаг 2: Пытаемся залогиниться с неверным паролем
    response = client.post(
        "/api/v1/users/login",
        data={"username": "wrongpassuser", "password": "wrongpassword"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Неверное имя пользователя или пароль"


@pytest.mark.anyio
async def test_login_nonexistent_user(client: TestClient):
    """
    Тест на ошибку при входе несуществующего пользователя.
    Ожидаем статус 401.
    """
    response = client.post(
        "/api/v1/users/login",
        data={"username": "ghost", "password": "ghostpassword"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Неверное имя пользователя или пароль"


# ------------------- Тесты защищенных эндпоинтов -------------------

@pytest.mark.anyio
async def test_get_current_user_success(client: TestClient):
    """
    Тест на успешное получение данных о себе (/me) с валидным токеном.
    Ожидаем статус 200 и данные пользователя.
    """
    # Шаг 1: Создаем пользователя
    client.post(
        "/api/v1/users/register",
        json={"username": "me_user", "password": "me_password"},
    )

    # Шаг 2: Логинимся, чтобы получить токен
    login_response = client.post(
        "/api/v1/users/login",
        data={"username": "me_user", "password": "me_password"},
    )
    token = login_response.json()["access_token"]

    # Шаг 3: Делаем запрос к защищенному эндпоинту с токеном в заголовках
    headers = {"Authorization": f"Bearer {token}"}
    response = client.get("/api/v1/users/me", headers=headers)

    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "me_user"


@pytest.mark.anyio
async def test_get_current_user_no_token(client: TestClient):
    """
    Тест на ошибку при доступе к /me без токена.
    Ожидаем статус 401.
    """
    response = client.get("/api/v1/users/me")

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"