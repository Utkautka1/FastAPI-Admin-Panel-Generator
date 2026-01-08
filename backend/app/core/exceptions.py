"""
Кастомные исключения для приложения
"""
from fastapi import HTTPException, status


class AdminException(HTTPException):
    """Базовое исключение для админ-панели"""
    def __init__(self, detail: str, status_code: int = status.HTTP_400_BAD_REQUEST):
        super().__init__(status_code=status_code, detail=detail)


class ModelNotRegisteredException(AdminException):
    """Исключение при попытке работы с незарегистрированной моделью"""
    def __init__(self, model_name: str):
        super().__init__(
            detail=f"Model {model_name} is not registered in admin panel",
            status_code=status.HTTP_404_NOT_FOUND
        )


class PermissionDeniedException(AdminException):
    """Исключение при отсутствии прав доступа"""
    def __init__(self, action: str, model_name: str):
        super().__init__(
            detail=f"Permission denied for action '{action}' on model '{model_name}'",
            status_code=status.HTTP_403_FORBIDDEN
        )
