from fastapi import APIRouter, BackgroundTasks, Depends, Query, Response

from src.api.dependencies import CurrentUser, get_task_service
from src.api.schemas.task import TaskCreate, TaskPage, TaskRead, TaskUpdate
from src.models.task import TaskPriority, TaskStatus
from src.services.task_service import TaskService
from src.utils.notifications import send_task_email

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("", response_model=TaskPage)
async def list_tasks(
    user: CurrentUser,
    service: TaskService = Depends(get_task_service),
    status: TaskStatus | None = None,
    priority: TaskPriority | None = None,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
) -> TaskPage:
    items, total = await service.list(user, status, priority, (page - 1) * size, size)
    return TaskPage(items=items, total=total, page=page, size=size)


@router.get("/{task_id}", response_model=TaskRead)
async def get_task(
    task_id: int,
    user: CurrentUser,
    service: TaskService = Depends(get_task_service),
) -> TaskRead:
    return await service.get(user, task_id)


@router.post("", response_model=TaskRead, status_code=201)
async def create_task(
    data: TaskCreate,
    user: CurrentUser,
    background: BackgroundTasks,
    service: TaskService = Depends(get_task_service),
) -> TaskRead:
    task = await service.create(user, data)
    background.add_task(send_task_email, user.email, task.title)
    return task


@router.put("/{task_id}", response_model=TaskRead)
async def update_task(
    task_id: int,
    data: TaskUpdate,
    user: CurrentUser,
    service: TaskService = Depends(get_task_service),
) -> TaskRead:
    return await service.update(user, task_id, data)


@router.delete("/{task_id}", status_code=204)
async def delete_task(
    task_id: int,
    user: CurrentUser,
    service: TaskService = Depends(get_task_service),
) -> Response:
    await service.delete(user, task_id)
    return Response(status_code=204)
