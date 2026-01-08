"""
Кастомные виджеты для полей в админ-панели
Позволяет настроить отображение и редактирование полей
"""
from typing import Any, Optional, Dict, List
from enum import Enum


class WidgetType(str, Enum):
    """Типы виджетов для полей"""
    TEXT = "text"  # Обычное текстовое поле
    TEXTAREA = "textarea"  # Многострочное текстовое поле
    NUMBER = "number"  # Числовое поле
    EMAIL = "email"  # Email поле
    URL = "url"  # URL поле
    PASSWORD = "password"  # Поле пароля
    DATE = "date"  # Поле даты
    DATETIME = "datetime"  # Поле даты и времени
    TIME = "time"  # Поле времени
    SELECT = "select"  # Выпадающий список
    MULTISELECT = "multiselect"  # Множественный выбор
    CHECKBOX = "checkbox"  # Чекбокс
    RADIO = "radio"  # Радио кнопки
    FILE = "file"  # Загрузка файла
    IMAGE = "image"  # Загрузка изображения
    RICH_TEXT = "rich_text"  # Rich text редактор
    COLOR = "color"  # Выбор цвета
    JSON = "json"  # JSON редактор
    CODE = "code"  # Редактор кода


class FieldWidget:
    """
    Класс для описания виджета поля
    Позволяет настроить отображение и поведение поля в формах
    """
    def __init__(
        self,
        widget_type: WidgetType,
        label: Optional[str] = None,
        placeholder: Optional[str] = None,
        help_text: Optional[str] = None,
        required: bool = False,
        readonly: bool = False,
        choices: Optional[List[tuple]] = None,
        min_value: Optional[float] = None,
        max_value: Optional[float] = None,
        step: Optional[float] = None,
        rows: int = 3,
        cols: int = 50,
        format: Optional[str] = None,
        validation_rules: Optional[Dict[str, Any]] = None,
    ):
        self.widget_type = widget_type  # Тип виджета
        self.label = label  # Подпись поля
        self.placeholder = placeholder  # Placeholder текст
        self.help_text = help_text  # Подсказка под полем
        self.required = required  # Обязательное поле
        self.readonly = readonly  # Только для чтения
        self.choices = choices  # Варианты для select/radio
        self.min_value = min_value  # Минимальное значение (для number)
        self.max_value = max_value  # Максимальное значение (для number)
        self.step = step  # Шаг для number
        self.rows = rows  # Количество строк для textarea
        self.cols = cols  # Количество колонок для textarea
        self.format = format  # Формат (для date, datetime)
        self.validation_rules = validation_rules or {}  # Дополнительные правила валидации
    
    def to_dict(self) -> Dict[str, Any]:
        """Преобразование в словарь для передачи на фронтенд"""
        return {
            "type": self.widget_type.value,
            "label": self.label,
            "placeholder": self.placeholder,
            "help_text": self.help_text,
            "required": self.required,
            "readonly": self.readonly,
            "choices": self.choices,
            "min_value": self.min_value,
            "max_value": self.max_value,
            "step": self.step,
            "rows": self.rows,
            "cols": self.cols,
            "format": self.format,
            "validation_rules": self.validation_rules,
        }


def get_widget_for_field(field_name: str, field_type: type, model_admin) -> FieldWidget:
    """
    Автоматическое определение виджета для поля на основе типа
    Можно переопределить в ModelAdmin через метод get_widget()
    """
    # Проверка кастомного виджета в ModelAdmin
    if hasattr(model_admin, 'get_widget'):
        custom_widget = model_admin.get_widget(field_name)
        if custom_widget:
            return custom_widget
    
    # Автоматическое определение на основе типа
    if field_type == bool:
        return FieldWidget(WidgetType.CHECKBOX)
    elif field_type == int or field_type == float:
        return FieldWidget(WidgetType.NUMBER)
    elif "email" in field_name.lower():
        return FieldWidget(WidgetType.EMAIL)
    elif "url" in field_name.lower() or "link" in field_name.lower():
        return FieldWidget(WidgetType.URL)
    elif "password" in field_name.lower():
        return FieldWidget(WidgetType.PASSWORD)
    elif "date" in field_name.lower() and "time" not in field_name.lower():
        return FieldWidget(WidgetType.DATE)
    elif "datetime" in field_name.lower() or "timestamp" in field_name.lower():
        return FieldWidget(WidgetType.DATETIME)
    elif "time" in field_name.lower():
        return FieldWidget(WidgetType.TIME)
    elif "image" in field_name.lower() or "photo" in field_name.lower():
        return FieldWidget(WidgetType.IMAGE)
    elif "file" in field_name.lower():
        return FieldWidget(WidgetType.FILE)
    elif "description" in field_name.lower() or "content" in field_name.lower() or "text" in field_name.lower():
        return FieldWidget(WidgetType.TEXTAREA, rows=5)
    elif "color" in field_name.lower():
        return FieldWidget(WidgetType.COLOR)
    else:
        return FieldWidget(WidgetType.TEXT)
