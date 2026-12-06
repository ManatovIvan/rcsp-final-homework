from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.task import Task, TaskPriority, TaskStatus


class TaskRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, task_id: int) -> Task | None:
        return await self.session.get(Task, task_id)

    async def list(
        self,
        user_id: int | None,
        status: TaskStatus | None = None,
        priority: TaskPriority | None = None,
        offset: int = 0,
        limit: int = 10,
    ) -> tuple[list[Task], int]:
        conditions = []
        if user_id is not None:
            conditions.append(Task.user_id == user_id)
        if status is not None:
            conditions.append(Task.status == status)
        if priority is not None:
            conditions.append(Task.priority == priority)

        total = await self.session.scalar(
            select(func.count()).select_from(Task).where(*conditions)
        )
        result = await self.session.execute(
            select(Task)
            .where(*conditions)
            .order_by(Task.id)
            .offset(offset)
            .limit(limit)
        )
        return list(result.scalars().all()), total or 0

    async def create(self, user_id: int, **data) -> Task:
        task = Task(user_id=user_id, **data)
        self.session.add(task)
        await self.session.flush()
        await self.session.refresh(task)
        return task

    async def update(self, task: Task, **data) -> Task:
        for field, value in data.items():
            setattr(task, field, value)
        await self.session.flush()
        await self.session.refresh(task)
        return task

    async def delete(self, task: Task) -> None:
        await self.session.delete(task)
        await self.session.flush()
