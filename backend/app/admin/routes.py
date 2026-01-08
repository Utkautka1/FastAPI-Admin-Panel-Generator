"""
Маршруты для админ-панели
Автоматически создает CRUD endpoints для зарегистрированных моделей
"""
from typing import Type, List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from fastapi.responses import JSONResponse, StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.core.database import get_db
from app.core.permissions import has_permission
from app.api.auth import get_current_user
from app.models.user import User
from app.admin.base import ModelAdmin
from app.admin.admin import Admin
from app.admin.utils import (
    serialize_model_instance,
    build_filter_query,
    build_search_query,
    build_order_query,
    create_pydantic_schema,
)
from app.admin.export import export_to_csv, export_to_excel, export_to_pdf
import json


def setup_admin_routes(app, admin: Admin):
    """
    Настройка базовых маршрутов админ-панели
    Создает общие endpoints для получения списка моделей и метаданных
    """
    router = APIRouter(prefix=admin.base_url, tags=["admin"])
    
    @router.get("/models")
    async def get_models():
        """
        Получить список всех зарегистрированных моделей
        Возвращает метаданные о моделях для фронтенда
        """
        models = []
        for model in admin.get_registered_models():
            model_admin = admin.get_model_admin(model)
            models.append({
                "name": model.__name__,
                "table_name": model.__tablename__,
                "list_display": model_admin.get_list_display(),
                "search_fields": model_admin.get_search_fields(),
                "list_filter": model_admin.get_list_filter(),
            })
        return {"models": models}
    
    app.include_router(router)


import re

def to_snake_case(name: str) -> str:
    name = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
    return re.sub('([a-z0-9])([A-Z])', r'\1_\2', name).lower()

def create_model_routes(app: Type, admin: Admin, model_admin: ModelAdmin):
    """
    Создание CRUD маршрутов для конкретной модели
    Автоматически генерирует endpoints для списка, создания, чтения, обновления и удаления
    """
    model = model_admin.model
    model_name = to_snake_case(model.__name__)
    router = APIRouter(prefix=f"{admin.base_url}/{model_name}", tags=[f"admin-{model_name}"])
    
    # Создание Pydantic схем
    CreateSchema = create_pydantic_schema(model, exclude=["id", "created_at", "updated_at"])
    UpdateSchema = create_pydantic_schema(model, exclude=["id", "created_at", "updated_at"])
    
    @router.get("/", response_model=Dict[str, Any])
    async def list_items(
        skip: int = Query(0, ge=0, description="Количество записей для пропуска"),  # Пагинация: пропуск
        limit: int = Query(25, ge=1, le=100, description="Количество записей на странице"),  # Пагинация: лимит
        search: Optional[str] = Query(None, description="Поисковый запрос"),  # Поиск
        ordering: Optional[str] = Query(None, description="Сортировка (например: -id,email)"),  # Сортировка
        current_user: User = Depends(get_current_user),  # Текущий пользователь
        db: AsyncSession = Depends(get_db),  # Сессия БД
    ):
        """
        Получить список записей модели
        Поддерживает пагинацию, поиск, фильтрацию и сортировку
        """
        # Проверка разрешения на чтение
        if not await has_permission(current_user, model.__name__, "read", db):
            raise HTTPException(status_code=403, detail="Permission denied")
        
        # Базовый запрос
        query = select(model)
        
        # Применение поиска
        search_fields = model_admin.get_search_fields()
        if search and search_fields:
            query = build_search_query(query, model, search_fields, search)
        
        # Применение сортировки
        if ordering:
            order_list = [o.strip() for o in ordering.split(",")]
            query = build_order_query(query, model, order_list)
        else:
            # Сортировка по умолчанию
            query = build_order_query(query, model, model_admin.get_ordering())
        
        # Подсчет общего количества записей (для пагинации)
        count_query = select(func.count()).select_from(model)
        if search and search_fields:
            count_query = build_search_query(count_query, model, search_fields, search)
        
        total_count = await db.scalar(count_query)
        
        # Получение записей с пагинацией
        result = await db.execute(query.offset(skip).limit(limit))
        items = result.scalars().all()
        
        # Сериализация результатов
        serialized_items = [serialize_model_instance(item) for item in items]
        
        return {
            "items": serialized_items,
            "total": total_count,
            "skip": skip,
            "limit": limit,
        }
    
    @router.post("/", response_model=Dict[str, Any])
    async def create_item(
        item_data: CreateSchema,  # Данные для создания (валидируются через Pydantic)
        db: AsyncSession = Depends(get_db),  # Сессия БД
    ):
        """
        Создать новую запись модели
        Данные валидируются через Pydantic схему
        """
        # Проверка разрешения на создание
        if not await has_permission(current_user, model.__name__, "create", db):
            raise HTTPException(status_code=403, detail="Permission denied")
        
        # Создание экземпляра модели из данных
        item_dict = item_data.model_dump(exclude_unset=True)
        new_item = model(**item_dict)
        
        # Сохранение через ModelAdmin (для возможности переопределения логики)
        saved_item = await model_admin.save_model(db, new_item, is_create=True)
        
        # Логирование в audit log
        await log_audit_action(db, "create", model, saved_item.id, None, item_dict)
        
        return serialize_model_instance(saved_item)
    
    @router.get("/{item_id}", response_model=Dict[str, Any])
    async def get_item(
        item_id: int,  # ID записи
        current_user: User = Depends(get_current_user),  # Текущий пользователь
        db: AsyncSession = Depends(get_db),  # Сессия БД
    ):
        """
        Получить одну запись по ID
        """
        # Проверка разрешения на чтение
        if not await has_permission(current_user, model.__name__, "read", db):
            raise HTTPException(status_code=403, detail="Permission denied")
        
        # Поиск записи в БД
        result = await db.execute(select(model).where(model.id == item_id))
        item = result.scalar_one_or_none()
        
        if not item:
            raise HTTPException(status_code=404, detail=f"{model.__name__} not found")
        
        return serialize_model_instance(item)
    
    @router.put("/{item_id}", response_model=Dict[str, Any])
    async def update_item(
        item_id: int,  # ID записи
        item_data: UpdateSchema,  # Данные для обновления (валидируются через Pydantic)
        current_user: User = Depends(get_current_user),  # Текущий пользователь
        db: AsyncSession = Depends(get_db),  # Сессия БД
    ):
        """
        Обновить запись модели
        Данные валидируются через Pydantic схему
        """
        # Проверка разрешения на обновление
        if not await has_permission(current_user, model.__name__, "update", db):
            raise HTTPException(status_code=403, detail="Permission denied")
        
        # Поиск записи в БД
        result = await db.execute(select(model).where(model.id == item_id))
        item = result.scalar_one_or_none()
        
        if not item:
            raise HTTPException(status_code=404, detail=f"{model.__name__} not found")
        
        # Сохранение старых значений для audit log
        old_values = serialize_model_instance(item)
        
        # Обновление полей
        update_data = item_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(item, field, value)
        
        # Сохранение через ModelAdmin
        saved_item = await model_admin.save_model(db, item, is_create=False)
        
        # Логирование в audit log
        await log_audit_action(db, "update", model, item_id, old_values, update_data)
        
        return serialize_model_instance(saved_item)
    
    @router.delete("/{item_id}")
    async def delete_item(
        item_id: int,  # ID записи
        current_user: User = Depends(get_current_user),  # Текущий пользователь
        db: AsyncSession = Depends(get_db),  # Сессия БД
    ):
        """
        Удалить запись модели
        """
        # Проверка разрешения на удаление
        if not await has_permission(current_user, model.__name__, "delete", db):
            raise HTTPException(status_code=403, detail="Permission denied")
        
        # Поиск записи в БД
        result = await db.execute(select(model).where(model.id == item_id))
        item = result.scalar_one_or_none()
        
        if not item:
            raise HTTPException(status_code=404, detail=f"{model.__name__} not found")
        
        # Сохранение данных для audit log
        old_values = serialize_model_instance(item)
        
        # Удаление через ModelAdmin
        await model_admin.delete_model(db, item)
        
        # Логирование в audit log
        await log_audit_action(db, "delete", model, item_id, old_values, None)
        
        return {"message": f"{model.__name__} deleted successfully"}
    
    @router.post("/batch-delete")
    async def batch_delete(
        item_ids: List[int],  # Список ID для удаления
        db: AsyncSession = Depends(get_db),  # Сессия БД
    ):
        """
        Массовое удаление записей
        Batch operation для удаления нескольких записей одновременно
        """
        deleted_count = 0
        
        for item_id in item_ids:
            result = await db.execute(select(model).where(model.id == item_id))
            item = result.scalar_one_or_none()
            
            if item:
                old_values = serialize_model_instance(item)
                await model_admin.delete_model(db, item)
                await log_audit_action(db, "delete", model, item_id, old_values, None)
                deleted_count += 1
        
        return {"message": f"Deleted {deleted_count} items", "count": deleted_count}
    
    @router.get("/export/csv")
    async def export_csv(
        db: AsyncSession = Depends(get_db),  # Сессия БД
    ):
        """
        Экспорт данных в CSV
        Возвращает CSV файл со всеми записями модели
        """
        # Получение всех записей
        result = await db.execute(select(model))
        items = result.scalars().all()
        
        # Экспорт в CSV
        csv_data = export_to_csv(model, items, model_admin.get_list_display())
        
        return StreamingResponse(
            iter([csv_data]),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename={model_name}.csv"}
        )
    
    @router.get("/export/excel")
    async def export_excel(
        db: AsyncSession = Depends(get_db),  # Сессия БД
    ):
        """
        Экспорт данных в Excel
        Возвращает Excel файл со всеми записями модели
        """
        # Получение всех записей
        result = await db.execute(select(model))
        items = result.scalars().all()
        
        # Экспорт в Excel
        excel_data = await export_to_excel(model, items, model_admin.get_list_display())
        
        return StreamingResponse(
            excel_data,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename={model_name}.xlsx"}
        )
    
    @router.get("/export/pdf")
    async def export_pdf(
        db: AsyncSession = Depends(get_db),  # Сессия БД
    ):
        """
        Экспорт данных в PDF
        Возвращает PDF файл со всеми записями модели
        """
        # Получение всех записей
        result = await db.execute(select(model))
        items = result.scalars().all()
        
        # Экспорт в PDF
        pdf_data = await export_to_pdf(model, items, model_admin.get_list_display())
        
        return StreamingResponse(
            pdf_data,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={model_name}.pdf"}
        )
    
    # Подключение расширений (графики и кастомные действия)
    from app.admin.extensions import setup_charts_extension, setup_custom_actions_extension
    setup_charts_extension(router, model, model_admin)
    setup_custom_actions_extension(router, model, model_admin)
    
    # Подключение роутера к приложению
    app.include_router(router)


async def log_audit_action(
    db: AsyncSession,
    action: str,
    model: Type,
    model_id: int,
    old_values: Optional[Dict],
    new_values: Optional[Dict],
):
    """
    Логирование действия в audit log
    Сохраняет информацию о том, кто, когда и что изменил
    """
    try:
        from app.models.audit_log import AuditLog
        
        # Определение изменений
        changes = None
        if old_values and new_values:
            changes = {}
            for key, new_value in new_values.items():
                old_value = old_values.get(key)
                if old_value != new_value:
                    changes[key] = {"old": old_value, "new": new_value}
        
        # Создание записи audit log
        audit_entry = AuditLog(
            model_name=model.__name__,
            model_id=model_id,
            action=action,
            changes=changes,
        )
        
        db.add(audit_entry)
        await db.commit()
    except Exception:
        # Игнорируем ошибки логирования, чтобы не нарушить основную операцию
        pass
