import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react'

// Типы для языков
type Language = 'ru' | 'en'

interface I18nContextType {
  language: Language
  setLanguage: (lang: Language) => void
  t: (key: string) => string
}

const translations: Record<Language, Record<string, string>> = {
  ru: {
    'admin.panel': 'Админ-панель',
    'admin.models': 'Модели',
    'admin.create': 'Создать',
    'admin.edit': 'Редактировать',
    'admin.delete': 'Удалить',
    'admin.save': 'Сохранить',
    'admin.cancel': 'Отмена',
    'admin.search': 'Поиск',
    'admin.filter': 'Фильтр',
    'admin.export': 'Экспорт',
    'admin.actions': 'Действия',
    'admin.select.all': 'Выбрать все',
    'admin.no.data': 'Нет данных',
    'admin.loading': 'Загрузка...',
    'admin.error': 'Ошибка',
    'admin.success': 'Успешно',
    'admin.dashboard': 'Дашборд',
    'admin.logout': 'Выход',
  },
  en: {
    'admin.panel': 'Admin Panel',
    'admin.models': 'Models',
    'admin.create': 'Create',
    'admin.edit': 'Edit',
    'admin.delete': 'Delete',
    'admin.save': 'Save',
    'admin.cancel': 'Cancel',
    'admin.search': 'Search',
    'admin.filter': 'Filter',
    'admin.export': 'Export',
    'admin.actions': 'Actions',
    'admin.select.all': 'Select All',
    'admin.no.data': 'No data',
    'admin.loading': 'Loading...',
    'admin.error': 'Error',
    'admin.success': 'Success',
    'admin.dashboard': 'Dashboard',
    'admin.logout': 'Logout',
  },
}

const I18nContext = createContext<I18nContextType | undefined>(undefined)

export const I18nProvider = ({ children }: { children: ReactNode }) => {
  // Загрузка языка из localStorage или настройки по умолчанию
  const [language, setLanguageState] = useState<Language>(() => {
    const saved = localStorage.getItem('language')
    return (saved === 'ru' || saved === 'en') ? saved : 'ru'
  })

  // Функция перевода
  const t = (key: string): string => {
    return translations[language]?.[key] || key
  }

  // Установка языка
  const setLanguage = (lang: Language) => {
    setLanguageState(lang)
    localStorage.setItem('language', lang)
  }

  // Сохранение языка при изменении
  useEffect(() => {
    localStorage.setItem('language', language)
  }, [language])

  return (
    <I18nContext.Provider value={{ language, setLanguage, t }}>
      {children}
    </I18nContext.Provider>
  )
}

export const useI18n = () => {
  const context = useContext(I18nContext)
  if (context === undefined) {
    throw new Error('useI18n must be used within an I18nProvider')
  }
  return context
}
