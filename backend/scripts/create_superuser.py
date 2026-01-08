"""
Скрипт для создания суперпользователя
Использование: python scripts/create_superuser.py
"""
import asyncio
import sys
from pathlib import Path

# Добавление корневой директории проекта в sys.path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import select
from app.core.database import AsyncSessionLocal
from app.models.user import User
from app.core.security import get_password_hash


async def create_superuser():
    """Создание суперпользователя"""
    async with AsyncSessionLocal() as db:
        # Запрос данных
        email = input("Email: ")
        username = input("Username: ")
        password = input("Password: ")
        full_name = input("Full name (optional): ") or None
        
        # Проверка существования пользователя
        result = await db.execute(select(User).where(User.email == email))
        existing_user = result.scalar_one_or_none()
        if existing_user:
            print(f"Пользователь с email {email} уже существует!")
            return
        
        result = await db.execute(select(User).where(User.username == username))
        existing_user = result.scalar_one_or_none()
        if existing_user:
            print(f"Пользователь с username {username} уже существует!")
            return
        
        # Создание пользователя
        user = User(
            email=email,
            username=username,
            hashed_password=get_password_hash(password),
            full_name=full_name,
            is_superuser=True,
            is_active=True,
        )
        
        db.add(user)
        await db.commit()
        
        print(f"Суперпользователь {email} успешно создан!")


if __name__ == "__main__":
    asyncio.run(create_superuser())
