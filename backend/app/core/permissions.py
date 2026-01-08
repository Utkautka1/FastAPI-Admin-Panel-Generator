"""
Система проверки разрешений
Расширенная система для управления доступом к моделям и действиям
"""
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from app.models.user import User
from app.models.role import Role, Permission


async def has_permission(
    user: User,
    model_name: str,
    action: str,
    db: AsyncSession
) -> bool:
    """
    Проверка наличия разрешения у пользователя
    user - пользователь
    model_name - название модели
    action - действие (create, read, update, delete, export)
    db - сессия БД
    """
    # Суперпользователь имеет все права
    if user.is_superuser:
        return True
    
    # Неактивный пользователь не имеет прав
    if not user.is_active:
        return False
    
    # Поиск разрешения
    permission_query = select(Permission).where(
        and_(
            Permission.model_name == model_name,
            Permission.action == action
        )
    )
    permission_result = await db.execute(permission_query)
    permission = permission_result.scalar_one_or_none()
    
    if not permission:
        # Если разрешение не существует, разрешаем доступ (для обратной совместимости)
        return True
    
    # Проверка ролей пользователя
    user_roles_query = select(Role).join(Role.users).where(User.id == user.id)
    user_roles_result = await db.execute(user_roles_query)
    user_roles = user_roles_result.scalars().all()
    
    # Проверка наличия разрешения в ролях пользователя
    for role in user_roles:
        if permission in role.permissions:
            return True
    
    return False


async def get_user_permissions(user: User, db: AsyncSession) -> List[dict]:
    """
    Получить все разрешения пользователя
    Возвращает список разрешений в формате {model_name, action}
    """
    if user.is_superuser:
        # Суперпользователь имеет все разрешения
        return [{"model_name": "*", "action": "*"}]
    
    permissions = []
    user_roles_query = select(Role).join(Role.users).where(User.id == user.id)
    user_roles_result = await db.execute(user_roles_query)
    user_roles = user_roles_result.scalars().all()
    
    for role in user_roles:
        for permission in role.permissions:
            perm_dict = {
                "model_name": permission.model_name,
                "action": permission.action
            }
            if perm_dict not in permissions:
                permissions.append(perm_dict)
    
    return permissions


async def create_permission(
    name: str,
    model_name: str,
    action: str,
    description: Optional[str] = None,
    db: AsyncSession = None
) -> Permission:
    """
    Создание нового разрешения
    """
    permission = Permission(
        name=name,
        model_name=model_name,
        action=action,
        description=description
    )
    db.add(permission)
    await db.commit()
    await db.refresh(permission)
    return permission


async def assign_permission_to_role(
    role_id: int,
    permission_id: int,
    db: AsyncSession
) -> bool:
    """
    Назначение разрешения роли
    """
    role_result = await db.execute(select(Role).where(Role.id == role_id))
    role = role_result.scalar_one_or_none()
    
    permission_result = await db.execute(select(Permission).where(Permission.id == permission_id))
    permission = permission_result.scalar_one_or_none()
    
    if not role or not permission:
        return False
    
    if permission not in role.permissions:
        role.permissions.append(permission)
        await db.commit()
    
    return True
