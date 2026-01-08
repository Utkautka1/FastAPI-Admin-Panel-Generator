"""
Модуль безопасности: аутентификация, авторизация, JWT токены
"""
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
import bcrypt
from app.core.config import settings


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Проверка пароля
    Сравнивает обычный пароль с хешированным
    """
    # Преобразование строк в байты для bcrypt
    return bcrypt.checkpw(
        plain_password.encode('utf-8'),
        hashed_password.encode('utf-8') if isinstance(hashed_password, str) else hashed_password
    )


def get_password_hash(password: str) -> str:
    """
    Хеширование пароля
    Использует bcrypt для безопасного хранения паролей
    """
    # Генерация соли и хеширование пароля
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    # Возврат хеша в виде строки
    return hashed.decode('utf-8')


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Создание JWT токена
    data - данные для включения в токен (обычно user_id, email)
    expires_delta - время жизни токена (по умолчанию из настроек)
    """
    to_encode = data.copy()
    
    # Убеждаемся что sub - строка (для совместимости с JWT стандартом)
    if "sub" in to_encode:
        to_encode["sub"] = str(to_encode["sub"])
        print(f"[DEBUG CREATE] sub type: {type(to_encode['sub'])}, value: {to_encode['sub']}")
    
    # Установка времени истечения токена
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    
    # Кодирование токена с секретным ключом
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    print(f"[DEBUG CREATE] Token created successfully, sub in payload: {to_encode.get('sub')}")
    return encoded_jwt


def decode_access_token(token: str) -> Optional[dict]:
    """
    Декодирование JWT токена
    Возвращает данные из токена или None при ошибке
    """
    try:
        print(f"[DEBUG DECODE] Token to decode: {token[:30]}...")
        print(f"[DEBUG DECODE] SECRET_KEY: {settings.SECRET_KEY[:20]}...")
        print(f"[DEBUG DECODE] ALGORITHM: {settings.ALGORITHM}")
        # Декодирование с явным указанием что sub может быть строкой
        # options={"verify_sub": False} отключает проверку типа sub, но мы оставляем валидацию
        payload = jwt.decode(
            token, 
            settings.SECRET_KEY, 
            algorithms=[settings.ALGORITHM],
            options={"verify_sub": False}  # Отключаем строгую проверку типа sub
        )
        print(f"[DEBUG DECODE] Successfully decoded payload: {payload}")
        return payload
    except JWTError as e:
        print(f"[DEBUG DECODE] JWTError: {type(e).__name__}: {str(e)}")
        return None
