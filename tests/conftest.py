import pytest
from typing import AsyncGenerator
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from app.main import app
from app.database.database import get_db_session
from app.models.base import Base

# --- Настройка тестовой базы данных ---
TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"
engine = create_async_engine(TEST_DATABASE_URL)
TestingSessionLocal = async_sessionmaker(autocommit=False, autoflush=False, bind=engine)


def pytest_configure(config):
    config.addinivalue_line("markers", "anyio: mark the test as an anyio-driven test")

@pytest.fixture(params=["asyncio"])
def anyio_backend(request):
    return request.param


# --- Фикстура для создания и очистки таблиц (ДЛЯ КАЖДОГО ТЕСТА) ---
# Это медленно, но 100% надежно и решает все проблемы с изоляцией и event loop.
@pytest.fixture(scope="function", autouse=True)
async def setup_database():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

# --- Фикстура для изолированной сессии и TestClient ---
# Объединяем две фикстуры в одну для простоты.
@pytest.fixture(scope="function")
async def client() -> AsyncGenerator[TestClient, None]:
    # Создаем соединение и транзакцию для этого теста
    connection = await engine.connect()
    transaction = await connection.begin()
    session = TestingSessionLocal(bind=connection)

    # Переопределяем зависимость get_db_session
    def override_get_db_session():
        yield session

    app.dependency_overrides[get_db_session] = override_get_db_session

    # Предоставляем TestClient
    yield TestClient(app)

    # Откатываем транзакцию и закрываем соединение после теста
    del app.dependency_overrides[get_db_session]
    await session.close()
    await transaction.rollback()
    await connection.close()