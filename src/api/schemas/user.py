from datetime import datetime

from pydantic import BaseModel, ConfigDict

from src.models.user import UserRole


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    name: str
    role: UserRole
    created_at: datetime


class RoleUpdate(BaseModel):
    role: UserRole
