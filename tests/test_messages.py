import pytest
from fastapi.testclient import TestClient

VALID_PASSWORD = "StrongPwd1!"


# --- Вспомогательная функция для получения токена ---
# Она создает пользователя и возвращает токен. Идеально для подготовки тестов.
def get_auth_token(client: TestClient, username: str, password: str = VALID_PASSWORD) -> str:
    # Успешная регистрация
    response = client.post("/api/v1/users/register", json={"username": username, "password": password})
    assert response.status_code == 201

    # Успешный логин
    login_response = client.post("/api/v1/users/login", data={"username": username, "password": password})
    assert login_response.status_code == 200

    return login_response.json()["access_token"]


# ------------------- Тесты на CREATE -------------------

@pytest.mark.anyio
async def test_create_message_success(client: TestClient):
    """Тест на успешное создание сообщения авторизованным пользователем."""
    token = get_auth_token(client, username="msg_creator")
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post("/api/v1/messages/", headers=headers, json={"text": "Hello, tests!"})

    assert response.status_code == 200
    data = response.json()
    assert data["text"] == "Hello, tests!"
    assert data["user"]["username"] == "msg_creator"


@pytest.mark.anyio
async def test_create_empty_message_fail(client: TestClient):
    """Тест на ошибку при попытке создать пустое сообщение."""
    token = get_auth_token(client, username="empty_msg_user")
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post("/api/v1/messages/", headers=headers, json={"text": "   "})

    assert response.status_code == 400
    assert response.json()["detail"] == "Сообщение не может быть пустым"


@pytest.mark.anyio
async def test_create_message_unauthenticated_fail(client: TestClient):
    """Тест на ошибку при создании сообщения без аутентификации."""
    response = client.post("/api/v1/messages/", json={"text": "Secret message"})

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"


# ------------------- Тесты на READ -------------------

@pytest.mark.anyio
async def test_get_messages_success(client: TestClient):
    """Тест на успешное получение списка сообщений."""
    token1 = get_auth_token(client, username="user1")
    headers1 = {"Authorization": f"Bearer {token1}"}
    client.post("/api/v1/messages/", headers=headers1, json={"text": "Message 1"})

    token2 = get_auth_token(client, username="user2")
    headers2 = {"Authorization": f"Bearer {token2}"}
    client.post("/api/v1/messages/", headers=headers2, json={"text": "Message 2"})

    response = client.get("/api/v1/messages/", headers=headers1)

    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 2
    assert data[-2]["text"] == "Message 1"  # Проверяем предпоследнее
    assert data[-1]["text"] == "Message 2"  # Проверяем последнее


# ------------------- Тесты на UPDATE -------------------

@pytest.mark.anyio
async def test_update_own_message_success(client: TestClient):
    """Тест на успешное редактирование СВОЕГО сообщения."""
    token = get_auth_token(client, username="editor_user")
    headers = {"Authorization": f"Bearer {token}"}

    create_resp = client.post("/api/v1/messages/", headers=headers, json={"text": "Original text"})
    message_id = create_resp.json()["id"]

    update_data = {"text": "Updated text"}
    update_resp = client.put(f"/api/v1/messages/{message_id}", headers=headers, json=update_data)

    assert update_resp.status_code == 200
    data = update_resp.json()
    assert data["text"] == "Updated text"
    assert data["id"] == message_id


@pytest.mark.anyio
async def test_update_other_users_message_fail(client: TestClient):
    """Тест на ошибку при попытке отредактировать ЧУЖОЕ сообщение."""
    owner_token = get_auth_token(client, username="owner")
    attacker_token = get_auth_token(client, username="attacker")

    owner_headers = {"Authorization": f"Bearer {owner_token}"}
    create_resp = client.post("/api/v1/messages/", headers=owner_headers, json={"text": "Owner's message"})
    message_id = create_resp.json()["id"]

    attacker_headers = {"Authorization": f"Bearer {attacker_token}"}
    update_resp = client.put(f"/api/v1/messages/{message_id}", headers=attacker_headers, json={"text": "Hacked"})

    assert update_resp.status_code == 403  # Forbidden
    assert "редактировать чужое сообщение" in update_resp.json()["detail"]


# ------------------- Тесты на DELETE -------------------

@pytest.mark.anyio
async def test_delete_own_message_success(client: TestClient):
    """Тест на успешное удаление СВОЕГО сообщения."""
    token = get_auth_token(client, username="deleter_user")
    headers = {"Authorization": f"Bearer {token}"}
    create_resp = client.post("/api/v1/messages/", headers=headers, json={"text": "To be deleted"})
    message_id = create_resp.json()["id"]

    delete_resp = client.delete(f"/api/v1/messages/{message_id}", headers=headers)

    assert delete_resp.status_code == 204

    # Проверяем, что сообщение действительно удалено
    get_resp = client.get("/api/v1/messages/", headers=headers)
    messages = get_resp.json()
    assert not any(msg["id"] == message_id for msg in messages)


@pytest.mark.anyio
async def test_delete_other_users_message_fail(client: TestClient):
    """Тест на ошибку при попытке удалить ЧУЖОЕ сообщение."""
    owner_token = get_auth_token(client, username="owner2")
    attacker_token = get_auth_token(client, username="attacker2")

    owner_headers = {"Authorization": f"Bearer {owner_token}"}
    create_resp = client.post("/api/v1/messages/", headers=owner_headers, json={"text": "Another secret"})
    message_id = create_resp.json()["id"]

    attacker_headers = {"Authorization": f"Bearer {attacker_token}"}
    delete_resp = client.delete(f"/api/v1/messages/{message_id}", headers=attacker_headers)

    assert delete_resp.status_code == 403  # Forbidden
    assert "удалять чужое сообщение" in delete_resp.json()["detail"]