from src.repositories.task_repo import TaskRepository
from src.repositories.user_repo import UserRepository
from sqlalchemy.ext.asyncio import AsyncSession


class UnitOfWork:
    """Транзакция на запрос: репозитории делят одну сессию."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.users = UserRepository(session)
        self.tasks = TaskRepository(session)

    async def __aenter__(self) -> "UnitOfWork":
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        if exc_type is None:
            await self.commit()
        else:
            await self.rollback()

    async def commit(self) -> None:
        await self.session.commit()

    async def rollback(self) -> None:
        await self.session.rollback()
