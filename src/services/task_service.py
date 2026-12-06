from src.api.schemas.task import TaskCreate, TaskUpdate
from src.models.task import Task, TaskPriority, TaskStatus
from src.models.user import User, UserRole
from src.services.errors import NotFoundError, PermissionDeniedError
from src.utils.unit_of_work import UnitOfWork


class TaskService:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow

    async def list(
        self,
        user: User,
        status: TaskStatus | None,
        priority: TaskPriority | None,
        offset: int,
        limit: int,
    ) -> tuple[list[Task], int]:
        owner_id = None if user.role is UserRole.ADMIN else user.id
        return await self.uow.tasks.list(owner_id, status, priority, offset, limit)

    async def get(self, user: User, task_id: int) -> Task:
        task = await self._get_accessible(user, task_id)
        return task

    async def create(self, user: User, data: TaskCreate) -> Task:
        return await self.uow.tasks.create(user.id, **data.model_dump())

    async def update(self, user: User, task_id: int, data: TaskUpdate) -> Task:
        task = await self._get_accessible(user, task_id)
        return await self.uow.tasks.update(task, **data.model_dump(exclude_unset=True))

    async def delete(self, user: User, task_id: int) -> None:
        task = await self._get_accessible(user, task_id)
        await self.uow.tasks.delete(task)

    async def _get_accessible(self, user: User, task_id: int) -> Task:
        task = await self.uow.tasks.get(task_id)
        if task is None:
            raise NotFoundError("Задача не найдена")
        if user.role is not UserRole.ADMIN and task.user_id != user.id:
            raise PermissionDeniedError("Нет доступа к чужой задаче")
        return task
