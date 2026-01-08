"""
Пример расширенного использования FastAPI Admin Panel Generator
С кастомными методами, валидацией и дополнительной логикой
"""
from fastapi import FastAPI, Depends
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base, get_db
from app.admin import Admin, ModelAdmin
from app.api.auth import get_current_user
from app.models.user import User
from sqlalchemy.ext.asyncio import AsyncSession

app = FastAPI(title="Advanced Admin Panel Example")
admin = Admin(app, title="Advanced Admin", base_url="/admin")


# Пример модели BlogPost
class BlogPost(Base):
    __tablename__ = "blog_posts"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    slug = Column(String(200), nullable=False, unique=True)
    content = Column(Text)
    author_id = Column(Integer, ForeignKey("users.id"))
    is_published = Column(Boolean, default=False)
    views_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Связь с автором
    author = relationship("User", backref="posts")


# Расширенный админ-класс с кастомной логикой
class BlogPostAdmin(ModelAdmin):
    model = BlogPost
    
    # Настройки отображения
    list_display = ["id", "title", "author_id", "is_published", "views_count", "created_at"]
    search_fields = ["title", "slug", "content"]
    list_filter = ["is_published", "created_at"]
    ordering = ["-created_at"]
    readonly_fields = ["id", "created_at", "updated_at", "views_count"]
    
    # Группировка полей в формах
    fieldsets = [
        {
            "name": "Основная информация",
            "fields": ["title", "slug", "content"]
        },
        {
            "name": "Публикация",
            "fields": ["is_published", "author_id"]
        },
        {
            "name": "Статистика",
            "fields": ["views_count", "created_at", "updated_at"]
        }
    ]
    
    # Переопределение метода получения queryset
    async def get_queryset(self, db: AsyncSession, skip: int = 0, limit: int = 100):
        """Получить только опубликованные посты"""
        from sqlalchemy import select
        query = select(self.model).where(self.model.is_published == True)
        return await db.execute(query.offset(skip).limit(limit))
    
    # Переопределение метода сохранения
    async def save_model(
        self,
        db: AsyncSession,
        obj: BlogPost,
        is_create: bool = True,
        current_user: User = None
    ):
        """Сохранение с дополнительной логикой"""
        # Автоматическое создание slug из title
        if is_create and not obj.slug:
            obj.slug = obj.title.lower().replace(" ", "-")
        
        # Установка автора при создании
        if is_create and current_user:
            obj.author_id = current_user.id
        
        # Вызов родительского метода
        await super().save_model(db, obj, is_create)
        
        return obj
    
    # Переопределение метода удаления
    async def delete_model(self, db: AsyncSession, obj: BlogPost):
        """Мягкое удаление вместо физического"""
        obj.is_published = False
        await db.commit()
        await db.refresh(obj)
        return obj


# Регистрация с зависимостями
admin.register(BlogPostAdmin)
