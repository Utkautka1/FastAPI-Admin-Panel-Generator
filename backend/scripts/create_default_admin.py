"""
Скрипт для быстрого создания администратора по умолчанию
Email: admin@admin.com
Password: admin123
"""
import asyncio
import sys
from pathlib import Path

# Добавление корневой директории проекта в sys.path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import select
from app.core.database import AsyncSessionLocal, engine, Base
from app.models.user import User
from app.core.security import get_password_hash


async def init_db():
    """Инициализация базы данных"""
    # Создание всех таблиц
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def create_default_admin():
    """Создание администратора по умолчанию"""
    # Инициализация БД
    await init_db()
    
    async with AsyncSessionLocal() as db:
        # Данные администратора по умолчанию
        email = "admin@admin.com"
        username = "admin"
        password = "admin123"
        full_name = "Administrator"
        
        # Проверка существования пользователя
        result = await db.execute(select(User).where(User.email == email))
        existing_user = result.scalar_one_or_none()
        if existing_user:
            print(f"[OK] Администратор с email {email} уже существует!")
            print(f"     Email: {email}")
            print(f"     Username: {username}")
            print(f"     Password: admin123")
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
        
        print(f"[OK] Администратор успешно создан!")
        print(f"     Email: {email}")
        print(f"     Username: {username}")
        print(f"     Password: admin123")
        print(f"\n[!] ВАЖНО: Измените пароль после первого входа!")


if __name__ == "__main__":
    asyncio.run(create_default_admin())
