"""
CRUD операции для работы с администраторами
"""

from sqlalchemy import select
from database.models import Admin
from database.engine import async_session


async def is_admin(user_id: int) -> bool:
    """Проверяет, является ли пользователь администратором"""
    async with async_session() as session:
        stmt = select(Admin).where(Admin.user_id == user_id)
        result = await session.execute(stmt)
        admin = result.scalar_one_or_none()
        return admin is not None


async def get_all_admins() -> list[Admin]:
    """Получает список всех администраторов"""
    async with async_session() as session:
        stmt = select(Admin).order_by(Admin.created_at.asc())
        result = await session.execute(stmt)
        return result.scalars().all()


async def add_admin(user_id: int, username: str | None, added_by: int) -> Admin:
    """Добавляет нового администратора"""
    async with async_session() as session:
        new_admin = Admin(user_id=user_id, username=username, added_by=added_by)
        session.add(new_admin)
        await session.commit()
        await session.refresh(new_admin)
        return new_admin


async def remove_admin(user_id: int) -> bool:
    """Удаляет администратора"""
    async with async_session() as session:
        stmt = select(Admin).where(Admin.user_id == user_id)
        result = await session.execute(stmt)
        admin = result.scalar_one_or_none()

        if admin:
            await session.delete(admin)
            await session.commit()
            return True
        return False


async def init_super_admin(user_id: int, username: str | None = None) -> Admin:
    """Инициализирует супер-админа при первом запуске бота"""
    async with async_session() as session:
        stmt = select(Admin).where(Admin.user_id == user_id)
        result = await session.execute(stmt)
        existing_admin = result.scalar_one_or_none()

        if existing_admin:
            return existing_admin

        super_admin = Admin(user_id=user_id, username=username, added_by=user_id)
        session.add(super_admin)
        await session.commit()
        await session.refresh(super_admin)
        return super_admin
