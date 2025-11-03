import pytest
from fastapi.testclient import TestClient


def get_auth_token(client: TestClient, username: str = "testuser", password: str = "testpassword") -> str:
    client.post("/api/v1/users/register", json={"username": username, "password": password})
    login_response = client.post("/api/v1/users/login", data={"username": username, "password": password})
    return login_response.json()["access_token"]


# --- Тесты ---

@pytest.mark.anyio
async def test_create_message_success(client: TestClient):
    """Тест на успешное создание сообщения авторизованным пользователем."""
    token = get_auth_token(client, "msg_creator")
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        "/api/v1/messages/create",
        headers=headers,
        json={"text": "Hello, tests!"}
    )

    assert response.status_code == 200
    data = response.json()
    assert data["text"] == "Hello, tests!"
    assert data["user"]["username"] == "msg_creator"


@pytest.mark.anyio
async def test_create_empty_message_fail(client: TestClient):
    """Тест на ошибку при попытке создать пустое сообщение."""
    token = get_auth_token(client, "empty_msg_user")
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        "/api/v1/messages/create",
        headers=headers,
        json={"text": "   "}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Сообщение не может быть пустым"


@pytest.mark.anyio
async def test_create_message_unauthenticated_fail(client: TestClient):
    """Тест на ошибку при создании сообщения без токена аутентификации."""
    response = client.post(
        "/api/v1/messages/create",
        json={"text": "Secret message"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"


@pytest.mark.anyio
async def test_get_messages_success(client: TestClient):
    """Тест на успешное получение списка сообщений."""
    # Подготовка: создаем двух пользователей и несколько сообщений
    token1 = get_auth_token(client, "user1")
    headers1 = {"Authorization": f"Bearer {token1}"}
    client.post("/api/v1/messages/create", headers=headers1, json={"text": "Message 1 from user1"})

    token2 = get_auth_token(client, "user2")
    headers2 = {"Authorization": f"Bearer {token2}"}
    client.post("/api/v1/messages/create", headers=headers2, json={"text": "Message 2 from user2"})

    response = client.get("/api/v1/messages/get", headers=headers1)

    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 2
    assert data[0]["text"] == "Message 1 from user1"
    assert data[1]["user"]["username"] == "user2"