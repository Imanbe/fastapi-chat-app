import pytest
from fastapi.testclient import TestClient
from io import BytesIO

from tests.test_messages import get_auth_token


@pytest.mark.anyio
async def test_upload_file_success(client: TestClient):
    """Тест на успешную загрузку разрешенного файла."""
    token = get_auth_token(client, "file_uploader")
    headers = {"Authorization": f"Bearer {token}"}

    fake_file_content = b"fake png content"
    files = {"file": ("test.png", BytesIO(fake_file_content), "image/png")}

    response = client.post("/api/v1/files/upload", headers=headers, files=files)

    assert response.status_code == 200
    data = response.json()
    assert data["filename"] == "test.png"
    assert data["content_type"] == "image/png"
    assert "file_url" in data


@pytest.mark.anyio
async def test_upload_file_unauthenticated_fail(client: TestClient):
    """Тест на ошибку при загрузке файла без аутентификации."""
    files = {"file": ("test.png", b"content", "image/png")}
    response = client.post("/api/v1/files/upload", files=files)

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"


@pytest.mark.anyio
async def test_upload_file_too_large_fail(client: TestClient):
    """Тест на ошибку при загрузке слишком большого файла."""
    token = get_auth_token(client, "large_file_uploader")
    headers = {"Authorization": f"Bearer {token}"}

    large_content = b"a" * (6 * 1024 * 1024)
    files = {"file": ("large.png", BytesIO(large_content), "image/png")}

    response = client.post("/api/v1/files/upload", headers=headers, files=files)

    assert response.status_code == 413
    assert "Файл слишком большой" in response.json()["detail"]


@pytest.mark.anyio
async def test_upload_file_wrong_type_fail(client: TestClient):
    """Тест на ошибку при загрузке файла запрещенного типа."""
    token = get_auth_token(client, "wrong_type_uploader")
    headers = {"Authorization": f"Bearer {token}"}

    # Отправляем "фейковый" текстовый файл
    files = {"file": ("document.txt", b"some text", "text/plain")}

    response = client.post("/api/v1/files/upload", headers=headers, files=files)

    assert response.status_code == 400
    assert "Данный тип файла не разрешен" in response.json()["detail"]