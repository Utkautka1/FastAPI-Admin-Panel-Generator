"""
Pydantic схемы для модели User
Используются для валидации данных при создании и обновлении пользователей
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


class UserBase(BaseModel):
    """Базовая схема пользователя с общими полями"""
    email: EmailStr = Field(..., description="Email пользователя")  # Email с валидацией
    username: str = Field(..., min_length=3, max_length=100, description="Имя пользователя")  # Имя пользователя (3-100 символов)
    full_name: Optional[str] = Field(None, max_length=255, description="Полное имя")  # Полное имя (опционально)
    bio: Optional[str] = Field(None, description="Биография")  # Биография (опционально)


class UserCreate(UserBase):
    """Схема для создания пользователя"""
    password: str = Field(..., min_length=8, description="Пароль (минимум 8 символов)")  # Пароль (минимум 8 символов)


class UserUpdate(BaseModel):
    """Схема для обновления пользователя (все поля опциональны)"""
    email: Optional[EmailStr] = Field(None, description="Email пользователя")
    username: Optional[str] = Field(None, min_length=3, max_length=100, description="Имя пользователя")
    full_name: Optional[str] = Field(None, max_length=255, description="Полное имя")
    bio: Optional[str] = Field(None, description="Биография")
    is_active: Optional[bool] = Field(None, description="Активен ли пользователь")
    is_superuser: Optional[bool] = Field(None, description="Суперпользователь")


class UserInDB(UserBase):
    """Схема пользователя из базы данных (с системными полями)"""
    id: int  # ID пользователя
    is_active: bool  # Статус активности
    is_superuser: bool  # Статус суперпользователя
    created_at: datetime  # Дата создания
    updated_at: datetime  # Дата обновления
    
    class Config:
        from_attributes = True  # Позволяет создавать из SQLAlchemy моделей


class User(UserInDB):
    """Публичная схема пользователя (без чувствительных данных)"""
    pass


class UserLogin(BaseModel):
    """Схема для входа в систему"""
    email: EmailStr = Field(..., description="Email пользователя")  # Email для входа
    password: str = Field(..., description="Пароль")  # Пароль для входа


class Token(BaseModel):
    """Схема JWT токена"""
    access_token: str = Field(..., description="JWT токен доступа")  # Токен доступа
    token_type: str = Field(default="bearer", description="Тип токена")  # Тип токена (обычно "bearer")


class TokenData(BaseModel):
    """Данные из JWT токена"""
    user_id: Optional[int] = None  # ID пользователя из токена
    email: Optional[str] = None  # Email пользователя из токена
