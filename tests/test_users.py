import pytest
from fastapi.testclient import TestClient

VALID_PASSWORD = 'StrongPwd1!'
VALID_PASSWORD_2 = 'StrongPwd2!'


# ------------------- Тесты на регистрацию -------------------

@pytest.mark.anyio
async def test_register_user_success(client: TestClient):
    """
    Тест на успешную регистрацию нового пользователя.
    Ожидаем статус 201 и возврат данных пользователя без пароля.
    """
    response = client.post(
        "/api/v1/users/register",
        json={"username": "testuser", "password": VALID_PASSWORD},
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
        json={"username": "existinguser", "password": VALID_PASSWORD},
    )

    # Шаг 2: Пытаемся создать его еще раз
    response = client.post(
        "/api/v1/users/register",
        json={"username": "existinguser", "password": VALID_PASSWORD_2},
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
        json={"username": "loginuser", "password": VALID_PASSWORD},
    )

    # Шаг 2: Пытаемся залогиниться с правильными данными
    login_data = {"username": "loginuser", "password": VALID_PASSWORD}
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
        json={"username": "wrongpassuser", "password": VALID_PASSWORD},
    )

    # Шаг 2: Пытаемся залогиниться с неверным паролем
    response = client.post(
        "/api/v1/users/login",
        data={"username": "wrongpassuser", "password": VALID_PASSWORD_2},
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
        data={"username": "ghost", "password": VALID_PASSWORD},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Неверное имя пользователя или пароль"


@pytest.mark.anyio
async def test_delete_user_me_success(client: TestClient):
    """
   Тест на успешное удаление своего аккаунта.
   Ожидаем статус 204 и последующую ошибку 401 при попытке входа.
   """
    register_data = {"username": "to_be_deleted", "password": VALID_PASSWORD}
    response = client.post("/api/v1/users/register", json=register_data)
    assert response.status_code == 201

    login_response = client.post("/api/v1/users/login", data=register_data)
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    delete_response = client.delete("/api/v1/users/me", headers=headers)
    assert delete_response.status_code == 204

    final_login_response = client.post("/api/v1/users/login", data=register_data)
    assert final_login_response.status_code == 401  # Ожидаем ошибку "Unauthorized"


# ------------------- Тесты валидации пароля -------------------
@pytest.mark.parametrize(
    "password, expected_error_part",
    [
        ("short", "Пароль не соответствует требованиям безопасности"), # Слишком короткий
        ("nouppercase1!", "Пароль не соответствует требованиям безопасности"), # Нет заглавной
        ("NOLOWERCASE1!", "Пароль не соответствует требованиям безопасности"), # Нет строчной
        ("NoDigits!!", "Пароль не соответствует требованиям безопасности"), # Нет цифр
        ("NoSpecial1", "Пароль не соответствует требованиям безопасности"), # Нет спецсимвола
    ]
)
@pytest.mark.anyio
async def test_register_user_invalid_password(client: TestClient, password, expected_error_part):
    """
    Тест на ошибку при регистрации с невалидным паролем.
    Ожидаем статус 422 Unprocessable Entity.
    """
    response = client.post(
        "/api/v1/users/register",
        json={"username": "testuser", "password": password},
    )
    assert response.status_code == 422
    data = response.json()
    assert expected_error_part in str(data["detail"])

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
        json={"username": "me_user", "password": VALID_PASSWORD},
    )

    # Шаг 2: Логинимся, чтобы получить токен
    login_response = client.post(
        "/api/v1/users/login",
        data={"username": "me_user", "password": VALID_PASSWORD},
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