"""
Базовые классы для админ-панели
Определяет интерфейс для работы с моделями в админке
"""
from typing import List, Optional, Dict, Any, Type
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import inspect
from pydantic import BaseModel


class AdminField:
    """
    Класс для описания поля модели в админ-панели
    Позволяет настроить отображение и поведение поля
    """
    def __init__(
        self,
        name: str,
        label: Optional[str] = None,
        readonly: bool = False,
        required: bool = True,
        field_type: Optional[str] = None,
        choices: Optional[List[tuple]] = None,
    ):
        self.name = name  # Название поля в модели
        self.label = label or name.title()  # Отображаемое название (по умолчанию - название поля)
        self.readonly = readonly  # Только для чтения
        self.required = required  # Обязательное поле
        self.field_type = field_type  # Тип поля (string, integer, boolean, date, etc.)
        self.choices = choices  # Список вариантов для выбора (для select полей)


class ModelAdmin:
    """
    Базовый класс для настройки отображения модели в админ-панели
    Наследуется для каждой модели, которую нужно добавить в админку
    """
    model: Type = None  # SQLAlchemy модель (обязательно переопределить)
    list_display: List[str] = []  # Поля для отображения в списке
    list_filter: List[str] = []  # Поля для фильтрации
    search_fields: List[str] = []  # Поля для поиска
    ordering: List[str] = ["-id"]  # Сортировка по умолчанию (по убыванию ID)
    readonly_fields: List[str] = []  # Поля только для чтения
    exclude_fields: List[str] = []  # Поля, которые не показывать
    fieldsets: Optional[List[Dict[str, Any]]] = None  # Группировка полей в формы
    list_per_page: int = 25  # Количество записей на странице
    date_hierarchy: Optional[str] = None  # Поле для иерархии по датам
    actions: List[str] = []  # Кастомные действия (batch operations)
    
    def __init__(self, model: Type = None):
        """
        Инициализация ModelAdmin
        model - SQLAlchemy модель (если не указана в классе)
        """
        if model:
            self.model = model
        
        if not self.model:
            raise ValueError("Model must be specified")
    
    def get_list_display(self) -> List[str]:
        """
        Получить список полей для отображения
        Если list_display пуст, возвращает все поля модели
        """
        if self.list_display:
            return self.list_display
        
        # Автоматическое определение полей из модели
        inspector = inspect(self.model)
        return [column.name for column in inspector.columns if column.name != "id"]
    
    def get_search_fields(self) -> List[str]:
        """Получить список полей для поиска"""
        return self.search_fields
    
    def get_list_filter(self) -> List[str]:
        """Получить список полей для фильтрации"""
        return self.list_filter
    
    def get_ordering(self) -> List[str]:
        """Получить сортировку по умолчанию"""
        return self.ordering
    
    def get_readonly_fields(self) -> List[str]:
        """Получить список полей только для чтения"""
        return self.readonly_fields
    
    def get_exclude_fields(self) -> List[str]:
        """Получить список исключенных полей"""
        return self.exclude_fields
    
    def get_fieldsets(self) -> Optional[List[Dict[str, Any]]]:
        """Получить группировку полей"""
        return self.fieldsets
    
    async def get_queryset(self, db: AsyncSession, skip: int = 0, limit: int = 100):
        """
        Получить queryset для списка записей
        Можно переопределить для кастомной фильтрации
        """
        from sqlalchemy import select
        query = select(self.model)
        return await db.execute(query.offset(skip).limit(limit))
    
    async def save_model(self, db: AsyncSession, obj: Any, is_create: bool = True):
        """
        Сохранение модели
        Можно переопределить для дополнительной логики перед сохранением
        is_create - True если создание, False если обновление
        """
        if is_create:
            db.add(obj)
        await db.commit()
        await db.refresh(obj)
        return obj
    
    async def delete_model(self, db: AsyncSession, obj: Any):
        """
        Удаление модели
        Можно переопределить для дополнительной логики перед удалением
        """
        await db.delete(obj)
        await db.commit()
        return obj
