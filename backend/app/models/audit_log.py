"""
Модель для истории изменений (audit log)
Отслеживает все изменения в моделях через админ-панель
"""
from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class AuditLog(Base):
    """
    Модель для логирования изменений
    Сохраняет информацию о том, кто, когда и что изменил
    """
    __tablename__ = "audit_logs"
    
    # Основные поля
    id = Column(Integer, primary_key=True, index=True)  # Уникальный идентификатор
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # ID пользователя, внесшего изменение
    model_name = Column(String(100), nullable=False, index=True)  # Название модели (например, "User")
    model_id = Column(Integer, nullable=False, index=True)  # ID измененной записи
    
    # Информация об изменении
    action = Column(String(50), nullable=False, index=True)  # Действие: create, update, delete
    changes = Column(JSON, nullable=True)  # JSON с изменениями полей (старое -> новое значение)
    ip_address = Column(String(45), nullable=True)  # IP адрес пользователя
    user_agent = Column(String(500), nullable=True)  # User-Agent браузера
    
    # Временная метка
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)  # Дата создания записи
    
    # Связь с пользователем
    user = relationship("User", backref="audit_logs")  # Связь с моделью User
