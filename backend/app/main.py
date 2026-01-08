"""
Главный файл приложения FastAPI
Инициализация приложения, подключение роутеров, настройка CORS
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from app.core.config import settings
from app.core.database import engine, Base
from app.api.auth import router as auth_router
from app.admin import Admin, ModelAdmin
from app.models.user import User
from app.models.audit_log import AuditLog
from app.models.role import Role, Permission
import html

# Создание rate limiter
limiter = Limiter(key_func=get_remote_address)

# Создание FastAPI приложения
app = FastAPI(
    title="FastAPI Admin Panel Generator",
    description="Автоматическая генерация админ-панели из моделей SQLAlchemy/Pydantic",
    version="1.0.0",
    docs_url="/docs" if settings.DEBUG else None,  # Swagger UI только в режиме отладки
    redoc_url="/redoc" if settings.DEBUG else None,  # ReDoc только в режиме отладки
)

# Подключение rate limiter
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Настройка CORS (Cross-Origin Resource Sharing)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list if settings.cors_origins_list else ["*"],  # Разрешенные источники
    allow_credentials=True,  # Разрешить cookies
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],  # Разрешенные HTTP методы
    allow_headers=["*"],  # Разрешить все заголовки
    expose_headers=["*"],  # Разрешить все заголовки в ответах
)

# Подключение роутеров
app.include_router(auth_router)

# Инициализация админ-панели
admin = Admin(app, title="FastAPI Admin", base_url="/admin")


# Регистрация моделей в админ-панели
class UserAdmin(ModelAdmin):
    """Админ-класс для модели User"""
    model = User
    list_display = ["id", "email", "username", "full_name", "is_active", "is_superuser", "created_at"]
    search_fields = ["email", "username", "full_name"]
    list_filter = ["is_active", "is_superuser", "created_at"]
    ordering = ["-created_at"]
    readonly_fields = ["id", "created_at", "updated_at"]


class AuditLogAdmin(ModelAdmin):
    """Админ-класс для модели AuditLog"""
    model = AuditLog
    list_display = ["id", "user_id", "model_name", "model_id", "action", "created_at"]
    search_fields = ["model_name", "action"]
    list_filter = ["action", "model_name", "created_at"]
    ordering = ["-created_at"]
    readonly_fields = ["id", "created_at"]


class RoleAdmin(ModelAdmin):
    """Админ-класс для модели Role"""
    model = Role
    list_display = ["id", "name", "description", "is_active", "created_at"]
    search_fields = ["name", "description"]
    list_filter = ["is_active", "created_at"]
    ordering = ["-created_at"]


class PermissionAdmin(ModelAdmin):
    """Админ-класс для модели Permission"""
    model = Permission
    list_display = ["id", "name", "model_name", "action", "description"]
    search_fields = ["name", "model_name", "action"]
    list_filter = ["model_name", "action"]
    ordering = ["name"]


# Регистрация админ-классов
admin.register(UserAdmin)
admin.register(AuditLogAdmin)
admin.register(RoleAdmin)
admin.register(PermissionAdmin)


@app.on_event("startup")
async def startup():
    """
    Действия при запуске приложения
    Создание таблиц в БД (если их нет)
    """
    # Вывод всех маршрутов для отладки
    for route in app.routes:
        if hasattr(route, "path"):
            print(f"[DEBUG ROUTE] {route.path} [{','.join(route.methods)}]")
            
    async with engine.begin() as conn:
        # Создание всех таблиц
        await conn.run_sync(Base.metadata.create_all)


@app.on_event("shutdown")
async def shutdown():
    """
    Действия при остановке приложения
    Закрытие соединений с БД
    """
    await engine.dispose()


@app.get("/")
async def root():
    """
    Корневой endpoint
    Возвращает информацию о приложении
    """
    return {
        "message": "FastAPI Admin Panel Generator",
        "version": "1.0.0",
        "docs": "/docs",
        "admin": "/admin",
    }
