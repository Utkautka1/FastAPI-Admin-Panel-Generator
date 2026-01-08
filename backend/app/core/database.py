"""
Настройка подключения к базе данных через SQLAlchemy
Используется async/await для асинхронной работы
"""
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base
from app.core.config import settings

# Создание async engine для подключения к БД
# Настройки пула из .env
engine = create_async_engine(
    settings.get_database_url(),
    echo=settings.DEBUG,  # Логирование SQL запросов в режиме отладки
    future=True,
    pool_pre_ping=settings.DB_POOL_PRE_PING,  # Проверка соединения перед использованием
    pool_size=settings.DB_POOL_SIZE,  # Размер пула соединений
    max_overflow=settings.DB_MAX_OVERFLOW,  # Максимальное количество дополнительных соединений
    # Для SQLite не нужен пул
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_TYPE else {},
)

# Создание фабрики сессий
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,  # Объекты не истекают после коммита
    autocommit=False,
    autoflush=False,
)

# Базовый класс для моделей SQLAlchemy
Base = declarative_base()


async def get_db() -> AsyncSession:
    """
    Dependency для получения сессии БД
    Используется в FastAPI endpoints через Depends()
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()  # Коммит изменений после успешного выполнения
        except Exception:
            await session.rollback()  # Откат при ошибке
            raise
        finally:
            await session.close()  # Закрытие сессии
