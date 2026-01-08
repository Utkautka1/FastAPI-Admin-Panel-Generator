"""
Модуль для экспорта данных в CSV, Excel и PDF
Использует pandas, openpyxl и reportlab для создания файлов
"""
from typing import List, Any, Type
from io import BytesIO
import csv
import pandas as pd
from app.admin.utils import serialize_model_instance
from app.core.config import settings


def export_to_csv(model: Type, items: List[Any], columns: List[str]) -> str:
    """
    Экспорт данных в CSV формат
    model - SQLAlchemy модель
    items - список экземпляров модели
    columns - список колонок для экспорта
    """
    # Создание списка словарей для экспорта
    data = []
    for item in items:
        item_dict = serialize_model_instance(item)
        # Фильтрация только нужных колонок
        filtered_dict = {col: item_dict.get(col, "") for col in columns if col in item_dict}
        data.append(filtered_dict)
    
    # Создание CSV строки
    output = []
    if data:
        # Заголовки
        output.append(",".join(columns))
        
        # Данные
        for row in data:
            values = []
            for col in columns:
                value = row.get(col, "")
                # Экранирование запятых и кавычек
                if isinstance(value, str):
                    value = value.replace('"', '""')
                    if "," in value or '"' in value or "\n" in value:
                        value = f'"{value}"'
                values.append(str(value))
            output.append(",".join(values))
    
    return "\n".join(output)


async def export_to_excel(model: Type, items: List[Any], columns: List[str]) -> BytesIO:
    """
    Экспорт данных в Excel формат
    model - SQLAlchemy модель
    items - список экземпляров модели
    columns - список колонок для экспорта
    """
    # Создание списка словарей для экспорта
    data = []
    for item in items:
        item_dict = serialize_model_instance(item)
        # Фильтрация только нужных колонок
        filtered_dict = {col: item_dict.get(col, "") for col in columns if col in item_dict}
        data.append(filtered_dict)
    
    # Создание DataFrame
    df = pd.DataFrame(data, columns=columns)
    
    # Создание Excel файла в памяти
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name=model.__name__)
    
    output.seek(0)
    return output


async def export_to_pdf(model: Type, items: List[Any], columns: List[str]) -> BytesIO:
    """
    Экспорт данных в PDF формат
    model - SQLAlchemy модель
    items - список экземпляров модели
    columns - список колонок для экспорта
    """
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import letter, A4
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.units import inch
        
        # Ограничение количества строк
        max_rows = min(len(items), settings.EXPORT_MAX_ROWS)
        items = items[:max_rows]
        
        # Создание PDF в памяти
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        elements = []
        
        # Стили
        styles = getSampleStyleSheet()
        
        # Заголовок
        title = Paragraph(f"<b>{model.__name__} - Экспорт данных</b>", styles['Title'])
        elements.append(title)
        elements.append(Spacer(1, 0.2 * inch))
        
        # Подготовка данных для таблицы
        data = []
        # Заголовки
        data.append([col.replace('_', ' ').title() for col in columns])
        
        # Данные
        for item in items:
            item_dict = serialize_model_instance(item)
            row = []
            for col in columns:
                value = item_dict.get(col, "")
                # Форматирование значений
                if isinstance(value, (dict, list)):
                    value = str(value)[:50]  # Ограничение длины
                row.append(str(value)[:100])  # Ограничение длины ячейки
            data.append(row)
        
        # Создание таблицы
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
        ]))
        
        elements.append(table)
        
        # Создание PDF
        doc.build(elements)
        buffer.seek(0)
        return buffer
    except ImportError:
        # Fallback если reportlab не установлен
        raise ImportError("reportlab is required for PDF export. Install it with: pip install reportlab")
