"""
Расширения для админ-панели
Графики, кастомные действия, статистика
"""
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, extract
from datetime import datetime, timedelta
from app.core.database import get_db


def setup_charts_extension(router: APIRouter, model, model_admin):
    """
    Настройка endpoints для графиков
    Создает API для получения данных для Chart.js
    """
    model_name = model.__name__.lower()
    
    @router.get(f"/{model_name}/charts/statistics")
    async def get_statistics(
        db: AsyncSession = Depends(get_db),  # Сессия БД
    ):
        """
        Получить общую статистику по модели
        Возвращает количество записей, последние изменения и т.д.
        """
        # Общее количество записей
        total_count = await db.scalar(select(func.count()).select_from(model))
        
        # Количество за последние 30 дней
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        if hasattr(model, "created_at"):
            recent_count = await db.scalar(
                select(func.count())
                .select_from(model)
                .where(model.created_at >= thirty_days_ago)
            )
        else:
            recent_count = 0
        
        return {
            "total": total_count,
            "recent_30_days": recent_count,
        }
    
    @router.get(f"/{model_name}/charts/timeline")
    async def get_timeline_data(
        days: int = Query(30, ge=1, le=365, description="Количество дней для анализа"),  # Период анализа
        db: AsyncSession = Depends(get_db),  # Сессия БД
    ):
        """
        Получить данные для временной шкалы (timeline chart)
        Группирует записи по датам для построения графика
        """
        if not hasattr(model, "created_at"):
            return {"data": []}
        
        # Начальная дата
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # Запрос с группировкой по дням
        query = (
            select(
                func.date(model.created_at).label("date"),
                func.count(model.id).label("count")
            )
            .where(model.created_at >= start_date)
            .group_by(func.date(model.created_at))
            .order_by(func.date(model.created_at))
        )
        
        result = await db.execute(query)
        rows = result.all()
        
        # Форматирование данных для Chart.js
        data = [
            {
                "date": row.date.isoformat() if hasattr(row.date, "isoformat") else str(row.date),
                "count": row.count
            }
            for row in rows
        ]
        
        return {"data": data}


def setup_custom_actions_extension(router: APIRouter, model, model_admin):
    """
    Настройка endpoints для кастомных действий
    Позволяет выполнять batch operations над записями
    """
    model_name = model.__name__.lower()
    
    @router.post(f"/{model_name}/actions/bulk-update")
    async def bulk_update(
        item_ids: List[int],  # Список ID для обновления
        updates: Dict[str, Any],  # Поля для обновления
        db: AsyncSession = Depends(get_db),  # Сессия БД
    ):
        """
        Массовое обновление записей
        Обновляет указанные поля у всех выбранных записей
        """
        updated_count = 0
        
        for item_id in item_ids:
            result = await db.execute(select(model).where(model.id == item_id))
            item = result.scalar_one_or_none()
            
            if item:
                # Обновление полей
                for field, value in updates.items():
                    if hasattr(item, field):
                        setattr(item, field, value)
                
                await db.commit()
                await db.refresh(item)
                updated_count += 1
        
        return {
            "message": f"Updated {updated_count} items",
            "count": updated_count
        }
    
    @router.post(f"/{model_name}/actions/duplicate")
    async def duplicate_items(
        item_ids: List[int],  # Список ID для дублирования
        db: AsyncSession = Depends(get_db),  # Сессия БД
    ):
        """
        Дублирование записей
        Создает копии выбранных записей
        """
        duplicated_count = 0
        
        for item_id in item_ids:
            result = await db.execute(select(model).where(model.id == item_id))
            original_item = result.scalar_one_or_none()
            
            if original_item:
                # Создание копии (исключая id и временные метки)
                item_dict = {}
                for column in model.__table__.columns:
                    if column.name not in ["id", "created_at", "updated_at"]:
                        value = getattr(original_item, column.name)
                        item_dict[column.name] = value
                
                # Создание новой записи
                new_item = model(**item_dict)
                db.add(new_item)
                await db.commit()
                await db.refresh(new_item)
                duplicated_count += 1
        
        return {
            "message": f"Duplicated {duplicated_count} items",
            "count": duplicated_count
        }
