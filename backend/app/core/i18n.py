"""
Модуль мультиязычности (i18n)
Поддержка нескольких языков в админ-панели
"""
from typing import Dict, Optional
from app.core.config import settings
import gettext
import os


# Словари переводов
TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "ru": {
        "admin.panel": "Админ-панель",
        "admin.models": "Модели",
        "admin.create": "Создать",
        "admin.edit": "Редактировать",
        "admin.delete": "Удалить",
        "admin.save": "Сохранить",
        "admin.cancel": "Отмена",
        "admin.search": "Поиск",
        "admin.filter": "Фильтр",
        "admin.export": "Экспорт",
        "admin.actions": "Действия",
        "admin.select.all": "Выбрать все",
        "admin.no.data": "Нет данных",
        "admin.loading": "Загрузка...",
        "admin.error": "Ошибка",
        "admin.success": "Успешно",
    },
    "en": {
        "admin.panel": "Admin Panel",
        "admin.models": "Models",
        "admin.create": "Create",
        "admin.edit": "Edit",
        "admin.delete": "Delete",
        "admin.save": "Save",
        "admin.cancel": "Cancel",
        "admin.search": "Search",
        "admin.filter": "Filter",
        "admin.export": "Export",
        "admin.actions": "Actions",
        "admin.select.all": "Select All",
        "admin.no.data": "No data",
        "admin.loading": "Loading...",
        "admin.error": "Error",
        "admin.success": "Success",
    },
}


def get_translation(language: Optional[str] = None) -> Dict[str, str]:
    """
    Получить словарь переводов для языка
    language - код языка (ru, en), если None - используется DEFAULT_LANGUAGE
    """
    lang = language or settings.DEFAULT_LANGUAGE
    if lang not in TRANSLATIONS:
        lang = settings.DEFAULT_LANGUAGE
    return TRANSLATIONS.get(lang, TRANSLATIONS[settings.DEFAULT_LANGUAGE])


def t(key: str, language: Optional[str] = None, default: Optional[str] = None) -> str:
    """
    Функция перевода
    key - ключ перевода
    language - язык (опционально)
    default - значение по умолчанию если перевод не найден
    """
    translations = get_translation(language)
    return translations.get(key, default or key)


def get_supported_languages() -> list:
    """Получить список поддерживаемых языков"""
    return settings.supported_languages_list
