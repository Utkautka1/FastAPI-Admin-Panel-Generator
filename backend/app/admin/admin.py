"""
Основной класс Admin для регистрации моделей и создания админ-панели
Аналог Django Admin для FastAPI
"""
from typing import Dict, Type, List, Optional
from fastapi import FastAPI
from app.admin.base import ModelAdmin


class Admin:
    """
    Класс для управления админ-панелью
    Регистрирует модели и создает CRUD endpoints
    """
    def __init__(self, app: FastAPI, title: str = "FastAPI Admin", base_url: str = "/admin"):
        """
        Инициализация Admin
        app - экземпляр FastAPI приложения
        title - заголовок админ-панели
        base_url - базовый URL для админ-панели
        """
        self.app = app  # FastAPI приложение
        self.title = title  # Заголовок админ-панели
        self.base_url = base_url  # Базовый URL
        self._registry: Dict[Type, ModelAdmin] = {}  # Реестр зарегистрированных моделей
        self._setup_routes()  # Настройка маршрутов
    
    def _setup_routes(self):
        """Настройка базовых маршрутов админ-панели"""
        from app.admin.routes import setup_admin_routes
        setup_admin_routes(self.app, self)  # Подключение маршрутов
    
    def register(self, model_admin: ModelAdmin, model: Optional[Type] = None):
        """
        Регистрация модели в админ-панели
        model_admin - экземпляр ModelAdmin или класс
        model - SQLAlchemy модель (если не указана в model_admin)
        """
        # Если передан класс, создаем экземпляр
        if isinstance(model_admin, type) and issubclass(model_admin, ModelAdmin):
            if model:
                model_admin = model_admin(model=model)
            else:
                model_admin = model_admin()
        
        # Проверка наличия модели
        if not model_admin.model:
            raise ValueError("Model must be specified in ModelAdmin")
        
        # Регистрация в реестре
        self._registry[model_admin.model] = model_admin
        
        # Создание CRUD endpoints для модели
        from app.admin.routes import create_model_routes
        create_model_routes(self.app, self, model_admin)
    
    def get_model_admin(self, model: Type) -> Optional[ModelAdmin]:
        """Получить ModelAdmin для модели"""
        return self._registry.get(model)
    
    def get_registered_models(self) -> List[Type]:
        """Получить список зарегистрированных моделей"""
        return list(self._registry.keys())
    
    def is_registered(self, model: Type) -> bool:
        """Проверить, зарегистрирована ли модель"""
        return model in self._registry
