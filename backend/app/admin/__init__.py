"""
FastAPI Admin Panel Generator
Основной модуль для регистрации моделей и генерации админ-панели
"""
from app.admin.admin import Admin, ModelAdmin
from app.admin.decorators import register

__all__ = ["Admin", "ModelAdmin", "register"]
