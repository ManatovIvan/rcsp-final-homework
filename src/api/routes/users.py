from fastapi import APIRouter, Depends

from src.api.dependencies import AdminUser, get_user_service
from src.api.schemas.user import RoleUpdate, UserRead
from src.services.user_service import UserService

router = APIRouter(prefix="/admin/users", tags=["admin"])


@router.get("", response_model=list[UserRead])
async def list_users(
    _: AdminUser,
    service: UserService = Depends(get_user_service),
) -> list[UserRead]:
    return await service.list_users()


@router.put("/{user_id}/role", response_model=UserRead)
async def change_role(
    user_id: int,
    data: RoleUpdate,
    _: AdminUser,
    service: UserService = Depends(get_user_service),
) -> UserRead:
    return await service.change_role(user_id, data.role)
