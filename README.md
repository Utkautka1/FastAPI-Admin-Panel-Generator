<p align="center">
  <img src="https://fastapi.tiangolo.com/img/logo-margin/logo-teal.png" width="200" alt="FastAPI Logo" />
</p>

<p align="center">
  <strong>FastAPI Admin Panel Generator</strong> - Production-ready admin panel generator for FastAPI applications
</p>

<p align="center">
  <a href="https://www.python.org/" target="_blank"><img src="https://img.shields.io/badge/python-3.11+-blue.svg?style=flat-square&logo=python" alt="Python" /></a>
  <a href="https://fastapi.tiangolo.com/" target="_blank"><img src="https://img.shields.io/badge/FastAPI-0.100+-009688.svg?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI" /></a>
  <a href="https://react.dev/" target="_blank"><img src="https://img.shields.io/badge/React-18-61DAFB.svg?style=flat-square&logo=react&logoColor=black" alt="React" /></a>
  <a href="https://mui.com/" target="_blank"><img src="https://img.shields.io/badge/MUI-5.0-007FFF.svg?style=flat-square&logo=mui&logoColor=white" alt="Material UI" /></a>
  <a href="https://www.docker.com/" target="_blank"><img src="https://img.shields.io/badge/Docker-Enabled-2496ED.svg?style=flat-square&logo=docker&logoColor=white" alt="Docker" /></a>
  <a href="LICENSE" target="_blank"><img src="https://img.shields.io/badge/License-MIT-green.svg?style=flat-square" alt="License" /></a>
</p>

---

## 📖 Описание

**FastAPI Admin Panel Generator** - это мощный инструмент для автоматической генерации админ-панелей из моделей SQLAlchemy/Pydantic для FastAPI приложений. Идеальный аналог Django Admin, но для современного асинхронного стека.

### Ключевые особенности

- 🚀 **Быстрый старт** - интеграция в существующий проект за пару строк кода
- 🎭 **Автоматический CRUD** - генерация интерфейсов для всех моделей
- 🎨 **Современный UI** - React + Material UI, темная тема, адаптивность
- 🔒 **Безопасность** - JWT, RBAC, Rate Limiting, защита от XSS
- 🌍 **Мультиязычность** - поддержка русского и английского языков
- 📦 **Экспорт данных** - CSV, Excel, PDF одной кнопкой
- 📊 **Визуализация** - встроенные графики и виджеты статистики

---

## 🔧 Технологии

### Core Technologies

<table>
  <tr>
    <td align="center" width="120">
      <img src="https://raw.githubusercontent.com/github/explore/main/topics/python/python.png" width="48" height="48" alt="Python" />
      <br>Python
    </td>
    <td align="center" width="120">
      <img src="https://fastapi.tiangolo.com/img/favicon.png" width="48" height="48" alt="FastAPI" />
      <br>FastAPI
    </td>
    <td align="center" width="120">
      <img src="https://raw.githubusercontent.com/github/explore/main/topics/react/react.png" width="48" height="48" alt="React" />
      <br>React
    </td>
    <td align="center" width="120">
      <img src="https://raw.githubusercontent.com/github/explore/main/topics/typescript/typescript.png" width="48" height="48" alt="TypeScript" />
      <br>TypeScript
    </td>
    <td align="center" width="120">
      <img src="https://www.docker.com/wp-content/uploads/2022/03/Moby-logo.png" width="48" height="48" alt="Docker" />
      <br>Docker
    </td>
  </tr>
</table>

### Backend Stack
- **[FastAPI](https://fastapi.tiangolo.com/)** - Современный веб-фреймворк
- **[SQLAlchemy](https://www.sqlalchemy.org/)** - ORM (асинхронная поддержка)
- **[Pydantic](https://docs.pydantic.dev/)** - Валидация данных
- **[Alembic](https://alembic.sqlalchemy.org/)** - Миграции базы данных

### Frontend Stack
- **[React](https://react.dev/)** - UI библиотека
- **[Material UI](https://mui.com/)** - Компоненты интерфейса
- **[Vite](https://vitejs.dev/)** - Сборщик
- **[Chart.js](https://www.chartjs.org/)** - Графики

---

## 🚀 Быстрый старт

### Docker Compose (Рекомендуется)

```bash
# Клонирование репозитория
git clone <repository-url>
cd fastapi-admin-generator

# Запуск
docker-compose up -d
```

Приложение будет доступно по адресу: `http://localhost:3000` (Frontend) и `http://localhost:8000` (Backend).

### Локальная разработка

```bash
# 1. Настройка Backend
cd backend
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
# source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
python run.py

# 2. Настройка Frontend
cd ../frontend
npm install
npm run dev
```

---

## 📚 Использование

### Простой пример

```python
from fastapi import FastAPI
from app.admin import Admin, ModelAdmin
from app.models import User

app = FastAPI()
admin = Admin(app, title="My Admin")

@admin.register(User)
class UserAdmin(ModelAdmin):
    list_display = ["id", "email", "is_active"]
    search_fields = ["email"]
```

### Возможности UI

Веб-интерфейс предоставляет полный контроль над вашими данными:

- **📊 Dashboard** - Статистика и графики активности
- **🔌 Models** - Управление записями (CRUD)
- **🔎 Filters** - Продвинутая фильтрация и поиск
- **📥 Export** - Выгрузка данных в удобном формате (CSV/Excel/PDF)

---

## 🔒 Безопасность

Встроенная защита включает:

- ✅ **JWT Authentication** - Безопасные сессии
- ✅ **Rate Limiting** - Защита от брутфорса
- ✅ **RBAC** - Ролевая модель доступа
- ✅ **Audit Log** - История всех изменений

---

## 🤝 Поддержка

Если вам понравился проект, поставьте ⭐️!

---

## 👨‍💻 Автор

**Дмитрий (Utkautka1)** - Full-stack разработчик

- 🌐 **Портфолио**: [dmitry-fullstack.vercel.app](https://dmitry-fullstack.vercel.app)
- 💻 **GitHub**: [@Utkautka1](https://github.com/Utkautka1)

---

## 📄 Лицензия

Проект распространяется под лицензией MIT. См. файл [LICENSE](LICENSE).

---

<p align="center">
  Made with ❤️ for developers
</p>
