"""
Пример базового использования FastAPI Admin Panel Generator
"""
from fastapi import FastAPI
from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.sql import func
from app.core.database import Base
from app.admin import Admin, ModelAdmin

# Создание FastAPI приложения
app = FastAPI(title="Example Admin Panel")

# Инициализация админ-панели
admin = Admin(app, title="Example Admin", base_url="/admin")


# Пример модели Product
class Product(Base):
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(String(500))
    price = Column(Integer, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


# Пример модели Category
class Category(Base):
    __tablename__ = "categories"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    slug = Column(String(100), nullable=False, unique=True)
    description = Column(String(500))
    created_at = Column(DateTime(timezone=True), server_default=func.now())


# Админ-класс для Product
class ProductAdmin(ModelAdmin):
    model = Product
    list_display = ["id", "name", "price", "is_active", "created_at"]
    search_fields = ["name", "description"]
    list_filter = ["is_active", "created_at"]
    ordering = ["-created_at"]
    readonly_fields = ["id", "created_at"]


# Админ-класс для Category
class CategoryAdmin(ModelAdmin):
    model = Category
    list_display = ["id", "name", "slug", "created_at"]
    search_fields = ["name", "slug", "description"]
    ordering = ["-created_at"]
    readonly_fields = ["id", "created_at"]


# Регистрация моделей
admin.register(ProductAdmin)
admin.register(CategoryAdmin)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
