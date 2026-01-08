"""
Конфигурация приложения
Настройки загружаются из переменных окружения через Pydantic Settings
"""
from pydantic_settings import BaseSettings
from typing import List, Optional


class Settings(BaseSettings):
    """Настройки приложения - все значения из .env файла"""
    
    # База данных (обязательные настройки из .env)
    DATABASE_TYPE: str  # postgresql, mysql, sqlite
    DATABASE_HOST: str
    DATABASE_PORT: int
    DATABASE_USER: str
    DATABASE_PASSWORD: str
    DATABASE_NAME: str
    DATABASE_URL: Optional[str] = None  # Автоматически формируется или можно указать напрямую
    
    # Безопасность
    SECRET_KEY: str  # Обязательно из .env
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # Настройки приложения
    DEBUG: bool = False
    ENVIRONMENT: str = "production"  # development, production, testing
    CORS_ORIGINS: str = ""  # Строка с запятыми, будет преобразована в список
    ALLOWED_HOSTS: str = "*"  # Строка с запятыми, будет преобразована в список
    
    # Логирование
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"  # json, text
    
    # Настройки пула соединений БД
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20
    DB_POOL_PRE_PING: bool = True
    
    # Настройки экспорта
    EXPORT_MAX_ROWS: int = 10000
    EXPORT_CHUNK_SIZE: int = 1000
    
    # Настройки файлов
    UPLOAD_MAX_SIZE: int = 10485760  # 10MB
    UPLOAD_ALLOWED_EXTENSIONS: str = "jpg,jpeg,png,gif,pdf,doc,docx"  # Строка с запятыми, будет преобразована в список
    
    # Настройки email (опционально)
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_FROM_EMAIL: Optional[str] = None
    
    # Настройки Redis (опционально, для кэширования)
    REDIS_HOST: Optional[str] = None
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: Optional[str] = None
    REDIS_DB: int = 0
    
    # Языковые настройки
    DEFAULT_LANGUAGE: str = "ru"
    SUPPORTED_LANGUAGES: str = "ru,en"  # Строка с запятыми, будет преобразована в список
    
    # Настройки темы
    DEFAULT_THEME: str = "dark"  # light, dark
    
    class Config:
        env_file = ".env"
        case_sensitive = True
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Преобразование CORS_ORIGINS из строки в список"""
        if not self.CORS_ORIGINS:
            return []
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]
    
    @property
    def allowed_hosts_list(self) -> List[str]:
        """Преобразование ALLOWED_HOSTS из строки в список"""
        if not self.ALLOWED_HOSTS or self.ALLOWED_HOSTS == "*":
            return ["*"]
        return [host.strip() for host in self.ALLOWED_HOSTS.split(",") if host.strip()]
    
    @property
    def supported_languages_list(self) -> List[str]:
        """Преобразование SUPPORTED_LANGUAGES из строки в список"""
        if not self.SUPPORTED_LANGUAGES:
            return ["ru"]
        return [lang.strip() for lang in self.SUPPORTED_LANGUAGES.split(",") if lang.strip()]
    
    @property
    def upload_allowed_extensions_list(self) -> List[str]:
        """Преобразование UPLOAD_ALLOWED_EXTENSIONS из строки в список"""
        if not self.UPLOAD_ALLOWED_EXTENSIONS:
            return []
        return [ext.strip() for ext in self.UPLOAD_ALLOWED_EXTENSIONS.split(",") if ext.strip()]
    
    def get_database_url(self) -> str:
        """Формирование DATABASE_URL на основе типа БД"""
        if self.DATABASE_URL:
            return self.DATABASE_URL
        
        if self.DATABASE_TYPE == "sqlite":
            return f"sqlite+aiosqlite:///./{self.DATABASE_NAME}.db"
        elif self.DATABASE_TYPE == "mysql":
            return f"mysql+aiomysql://{self.DATABASE_USER}:{self.DATABASE_PASSWORD}@{self.DATABASE_HOST}:{self.DATABASE_PORT}/{self.DATABASE_NAME}"
        else:  # postgresql
            return f"postgresql+asyncpg://{self.DATABASE_USER}:{self.DATABASE_PASSWORD}@{self.DATABASE_HOST}:{self.DATABASE_PORT}/{self.DATABASE_NAME}"


# Глобальный экземпляр настроек
settings = Settings()

# Установка DATABASE_URL если не указан напрямую
if not settings.DATABASE_URL:
    settings.DATABASE_URL = settings.get_database_url()
