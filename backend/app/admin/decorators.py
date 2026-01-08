"""
Декораторы для регистрации моделей в админ-панели
Позволяет использовать @admin.register(Model) как в Django
"""
from typing import Type, Callable
from app.admin.base import ModelAdmin


def register(model: Type = None, admin_class: Type[ModelAdmin] = ModelAdmin):
    """
    Декоратор для регистрации модели в админ-панели
    Использование:
        @admin.register(User)
        class UserAdmin(ModelAdmin):
            list_display = ["id", "email"]
    
    или
    
        @admin.register
        class UserAdmin(ModelAdmin):
            model = User
            list_display = ["id", "email"]
    """
    def decorator(model_admin_class: Type[ModelAdmin]):
        """Внутренний декоратор"""
        # Сохранение ссылки на модель в классе
        if model:
            model_admin_class.model = model
        return model_admin_class
    
    # Если декоратор вызван с моделью
    if model and isinstance(model, type):
        return decorator
    
    # Если декоратор вызван без аргументов
    return decorator
