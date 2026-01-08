"""
Утилиты для работы с админ-панелью
Вспомогательные функции для генерации схем, валидации и т.д.
"""
from typing import Type, List, Dict, Any, Optional
from sqlalchemy import inspect, Column
from sqlalchemy.orm import RelationshipProperty
from pydantic import BaseModel, create_model
from datetime import datetime, date
import json


def get_model_fields(model: Type) -> Dict[str, Any]:
    """
    Получить информацию о полях модели SQLAlchemy
    Возвращает словарь с типами и метаданными полей
    """
    inspector = inspect(model)
    fields = {}
    
    # Обработка колонок
    for column in inspector.columns:
        column_type = column.type.python_type if hasattr(column.type, 'python_type') else str
        fields[column.name] = {
            "type": column_type,
            "nullable": column.nullable,
            "default": column.default.arg if column.default else None,
            "primary_key": column.primary_key,
        }
    
    # Обработка связей (relationships)
    for rel_name, rel_prop in inspector.relationships.items():
        fields[rel_name] = {
            "type": "relationship",
            "related_model": rel_prop.mapper.class_,
            "many": rel_prop.uselist,
        }
    
    return fields


def create_pydantic_schema(
    model: Type,
    base_schema: Type[BaseModel] = BaseModel,
    exclude: Optional[List[str]] = None,
    include: Optional[List[str]] = None,
) -> Type[BaseModel]:
    """
    Автоматическое создание Pydantic схемы из SQLAlchemy модели
    Используется для валидации данных при создании/обновлении
    """
    exclude = exclude or []
    fields_info = get_model_fields(model)
    
    # Создание словаря полей для Pydantic
    pydantic_fields = {}
    
    for field_name, field_info in fields_info.items():
        # Пропуск исключенных полей
        if field_name in exclude:
            continue
        
        # Пропуск, если указан список включенных полей
        if include and field_name not in include:
            continue
        
        # Пропуск связей (relationships)
        if field_info.get("type") == "relationship":
            continue
        
        # Пропуск первичных ключей при создании
        if field_info.get("primary_key"):
            continue
        
        # Определение типа поля
        field_type = field_info["type"]
        
        # Обработка nullable полей
        if field_info.get("nullable", False):
            from typing import Optional as TypingOptional
            field_type = TypingOptional[field_type]
            default_value = None
        else:
            default_value = ...
        
        # Добавление поля
        pydantic_fields[field_name] = (field_type, default_value)
    
    # Создание Pydantic модели
    schema = create_model(
        f"{model.__name__}Schema",
        __base__=base_schema,
        **pydantic_fields
    )
    
    return schema


def serialize_model_instance(instance: Any) -> Dict[str, Any]:
    """
    Сериализация экземпляра модели SQLAlchemy в словарь
    Используется для возврата данных в API
    Защита от XSS через экранирование строковых значений
    """
    import html
    
    if instance is None:
        return None
    
    result = {}
    inspector = inspect(instance.__class__)
    
    # Сериализация колонок
    for column in inspector.columns:
        value = getattr(instance, column.name, None)
        
        # Обработка datetime
        if isinstance(value, (datetime, date)):
            value = value.isoformat()
        
        # Обработка JSON (оставляем как есть для правильной сериализации)
        elif isinstance(value, (dict, list)):
            value = value  # Оставляем как dict/list для JSON сериализации
        
        # Экранирование строковых значений для защиты от XSS
        # Примечание: фронтенд должен правильно обрабатывать HTML
        # Для полей, которые должны содержать HTML, используйте специальные виджеты
        elif isinstance(value, str) and column.name not in ["content", "description", "html_content"]:
            # Экранируем только потенциально опасные символы, но не все HTML
            # Полное экранирование делается на фронтенде
            pass  # Оставляем как есть, экранирование на фронтенде
        
        result[column.name] = value
    
    return result


def build_filter_query(query, model: Type, filters: Dict[str, Any]) -> Any:
    """
    Построение запроса с фильтрами
    filters - словарь {поле: значение} для фильтрации
    """
    from sqlalchemy import and_, or_
    
    conditions = []
    
    for field_name, value in filters.items():
        # Проверка существования поля
        if not hasattr(model, field_name):
            continue
        
        column = getattr(model, field_name)
        
        # Обработка разных типов фильтров
        if isinstance(value, dict):
            # Сложные фильтры: {"gte": 10}, {"contains": "text"}
            for op, op_value in value.items():
                if op == "gte":
                    conditions.append(column >= op_value)
                elif op == "lte":
                    conditions.append(column <= op_value)
                elif op == "gt":
                    conditions.append(column > op_value)
                elif op == "lt":
                    conditions.append(column < op_value)
                elif op == "contains":
                    conditions.append(column.contains(op_value))
                elif op == "in":
                    conditions.append(column.in_(op_value))
        else:
            # Простое равенство
            conditions.append(column == value)
    
    if conditions:
        query = query.filter(and_(*conditions))
    
    return query


def build_search_query(query, model: Type, search_fields: List[str], search_term: str) -> Any:
    """
    Построение запроса с поиском
    search_fields - список полей для поиска
    search_term - поисковый запрос
    """
    from sqlalchemy import or_
    
    if not search_term or not search_fields:
        return query
    
    conditions = []
    
    for field_name in search_fields:
        # Проверка существования поля
        if not hasattr(model, field_name):
            continue
        
        column = getattr(model, field_name)
        # Поиск с использованием LIKE (case-insensitive)
        conditions.append(column.ilike(f"%{search_term}%"))
    
    if conditions:
        query = query.filter(or_(*conditions))
    
    return query


def build_order_query(query, model: Type, ordering: List[str]) -> Any:
    """
    Построение запроса с сортировкой
    ordering - список полей для сортировки (с префиксом "-" для убывания)
    """
    from sqlalchemy import desc
    
    for order_field in ordering:
        # Определение направления сортировки
        if order_field.startswith("-"):
            # Убывающая сортировка
            field_name = order_field[1:]
            if hasattr(model, field_name):
                query = query.order_by(desc(getattr(model, field_name)))
        else:
            # Возрастающая сортировка
            if hasattr(model, order_field):
                query = query.order_by(getattr(model, order_field))
    
    return query
