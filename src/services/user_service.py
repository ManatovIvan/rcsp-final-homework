from src.api.schemas.auth import RegisterRequest
from src.core.security import hash_password, verify_password
from src.models.user import User, UserRole
from src.services.errors import AuthenticationError, ConflictError, NotFoundError
from src.utils.unit_of_work import UnitOfWork


class UserService:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow

    async def register(self, data: RegisterRequest) -> User:
        if await self.uow.users.get_by_email(data.email) is not None:
            raise ConflictError("Пользователь с таким email уже существует")
        return await self.uow.users.create(
            email=data.email,
            hashed_password=hash_password(data.password),
            name=data.name,
        )

    async def authenticate(self, email: str, password: str) -> User:
        user = await self.uow.users.get_by_email(email)
        if user is None or not verify_password(password, user.hashed_password):
            raise AuthenticationError("Неверный email или пароль")
        return user

    async def list_users(self) -> list[User]:
        return await self.uow.users.list()

    async def change_role(self, user_id: int, role: UserRole) -> User:
        user = await self.uow.users.get(user_id)
        if user is None:
            raise NotFoundError("Пользователь не найден")
        return await self.uow.users.update_role(user, role)
