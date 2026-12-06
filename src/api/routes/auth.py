from fastapi import APIRouter, Depends

from src.api.dependencies import CurrentUser, get_user_service
from src.api.schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from src.api.schemas.user import UserRead
from src.core.security import create_access_token
from src.services.user_service import UserService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserRead, status_code=201)
async def register(
    data: RegisterRequest,
    service: UserService = Depends(get_user_service),
) -> UserRead:
    return await service.register(data)


@router.post("/login", response_model=TokenResponse)
async def login(
    data: LoginRequest,
    service: UserService = Depends(get_user_service),
) -> TokenResponse:
    user = await service.authenticate(data.email, data.password)
    return TokenResponse(access_token=create_access_token(str(user.id)))


@router.get("/profile", response_model=UserRead)
async def profile(user: CurrentUser) -> UserRead:
    return user
