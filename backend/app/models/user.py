"""
Модель пользователя для системы аутентификации и авторизации
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from sqlalchemy.sql import func
from app.core.database import Base


class User(Base):
    """
    Модель пользователя
    Используется для аутентификации и управления доступом к админ-панели
    """
    __tablename__ = "users"
    
    # Основные поля
    id = Column(Integer, primary_key=True, index=True)  # Уникальный идентификатор
    email = Column(String(255), unique=True, index=True, nullable=False)  # Email (уникальный)
    username = Column(String(100), unique=True, index=True, nullable=False)  # Имя пользователя
    hashed_password = Column(String(255), nullable=False)  # Хешированный пароль
    full_name = Column(String(255), nullable=True)  # Полное имя
    
    # Статус и права
    is_active = Column(Boolean, default=True, nullable=False)  # Активен ли пользователь
    is_superuser = Column(Boolean, default=False, nullable=False)  # Суперпользователь (все права)
    
    # Метаданные
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)  # Дата создания
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)  # Дата обновления
    
    # Дополнительная информация
    bio = Column(Text, nullable=True)  # Биография пользователя
