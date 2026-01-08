# Многоэтапная сборка для оптимизации размера образа
# Этап 1: Сборка frontend
FROM node:18-alpine AS frontend-builder

WORKDIR /app/frontend

# Копирование package файлов
COPY frontend/package*.json ./

# Установка зависимостей
RUN npm ci

# Копирование исходного кода frontend
COPY frontend/ ./

# Сборка production версии
RUN npm run build

# Этап 2: Backend
FROM python:3.11-slim

WORKDIR /app

# Установка системных зависимостей
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Копирование requirements
COPY backend/requirements.txt ./

# Установка Python зависимостей
RUN pip install --no-cache-dir -r requirements.txt

# Копирование backend кода
COPY backend/ ./

# Копирование собранного frontend
COPY --from=frontend-builder /app/frontend/dist ./static

# Переменные окружения
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Открытие порта
EXPOSE 8000

# Команда запуска
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
