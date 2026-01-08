"""
Модели для системы ролей и разрешений
Позволяет управлять доступом пользователей к различным моделям и действиям
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Table, ForeignKey, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

# Связующая таблица для many-to-many связи пользователей и ролей
user_roles = Table(
    "user_roles",
    Base.metadata,
    Column("user_id", Integer, ForeignKey("users.id"), primary_key=True),  # ID пользователя
    Column("role_id", Integer, ForeignKey("roles.id"), primary_key=True),  # ID роли
)

# Связующая таблица для many-to-many связи ролей и разрешений
role_permissions = Table(
    "role_permissions",
    Base.metadata,
    Column("role_id", Integer, ForeignKey("roles.id"), primary_key=True),  # ID роли
    Column("permission_id", Integer, ForeignKey("permissions.id"), primary_key=True),  # ID разрешения
)


class Role(Base):
    """
    Модель роли
    Роли группируют разрешения и назначаются пользователям
    """
    __tablename__ = "roles"
    
    # Основные поля
    id = Column(Integer, primary_key=True, index=True)  # Уникальный идентификатор
    name = Column(String(100), unique=True, nullable=False, index=True)  # Название роли (уникальное)
    description = Column(Text, nullable=True)  # Описание роли
    
    # Статус
    is_active = Column(Boolean, default=True, nullable=False)  # Активна ли роль
    
    # Временные метки
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)  # Дата создания
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)  # Дата обновления
    
    # Связи
    users = relationship("User", secondary=user_roles, backref="roles")  # Пользователи с этой ролью
    permissions = relationship("Permission", secondary=role_permissions, backref="roles")  # Разрешения роли


class Permission(Base):
    """
    Модель разрешения
    Определяет конкретное действие, которое можно выполнить над моделью
    """
    __tablename__ = "permissions"
    
    # Основные поля
    id = Column(Integer, primary_key=True, index=True)  # Уникальный идентификатор
    name = Column(String(100), unique=True, nullable=False, index=True)  # Название разрешения (уникальное)
    model_name = Column(String(100), nullable=False, index=True)  # Название модели (например, "User")
    action = Column(String(50), nullable=False, index=True)  # Действие: create, read, update, delete, export
    
    # Описание
    description = Column(Text, nullable=True)  # Описание разрешения
    
    # Временные метки
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)  # Дата создания
