"""Создание администратора или повышение роли существующего пользователя.

Запуск: python -m scripts.create_admin admin@example.com password123
"""
import asyncio
import sys

from sqlalchemy import select

from src.core.database import SessionLocal
from src.core.security import hash_password
from src.models.user import User, UserRole


async def main(email: str, password: str) -> None:
    async with SessionLocal() as session:
        user = await session.scalar(select(User).where(User.email == email))
        if user is None:
            session.add(
                User(
                    email=email,
                    hashed_password=hash_password(password),
                    name="Admin",
                    role=UserRole.ADMIN,
                )
            )
            print(f"Создан администратор {email}")
        else:
            user.role = UserRole.ADMIN
            print(f"Пользователь {email} повышен до ADMIN")
        await session.commit()


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Использование: python -m scripts.create_admin <email> <password>")
    asyncio.run(main(sys.argv[1], sys.argv[2]))
