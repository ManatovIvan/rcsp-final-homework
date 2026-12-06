import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from testcontainers.community.postgres import PostgresContainer

from src.api.dependencies import get_uow
from src.core.database import Base
from src.main import app
from src.models import User, UserRole  # noqa: F401
from src.core.security import hash_password
from src.utils.unit_of_work import UnitOfWork


@pytest.fixture(scope="session")
def postgres():
    with PostgresContainer("postgres:15", driver=None) as container:
        yield container


@pytest.fixture(scope="session")
def database_url(postgres) -> str:
    return postgres.get_connection_url(driver="asyncpg")


@pytest_asyncio.fixture
async def session_factory(database_url):
    engine = create_async_engine(database_url)
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)
        await connection.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    yield factory
    await engine.dispose()


@pytest_asyncio.fixture
async def client(session_factory):
    async def override_get_uow():
        async with session_factory() as session:
            async with UnitOfWork(session) as uow:
                yield uow

    app.dependency_overrides[get_uow] = override_get_uow
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as http_client:
        yield http_client
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def user_token(client) -> str:
    await client.post(
        "/auth/register",
        json={"email": "user@example.com", "password": "password123", "name": "User"},
    )
    response = await client.post(
        "/auth/login", json={"email": "user@example.com", "password": "password123"}
    )
    return response.json()["access_token"]


@pytest_asyncio.fixture
async def second_user_token(client) -> str:
    await client.post(
        "/auth/register",
        json={"email": "other@example.com", "password": "password123", "name": "Other"},
    )
    response = await client.post(
        "/auth/login", json={"email": "other@example.com", "password": "password123"}
    )
    return response.json()["access_token"]


@pytest_asyncio.fixture
async def admin_token(client, session_factory) -> str:
    async with session_factory() as session:
        session.add(
            User(
                email="admin@example.com",
                hashed_password=hash_password("password123"),
                name="Admin",
                role=UserRole.ADMIN,
            )
        )
        await session.commit()
    response = await client.post(
        "/auth/login", json={"email": "admin@example.com", "password": "password123"}
    )
    return response.json()["access_token"]


def auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}
