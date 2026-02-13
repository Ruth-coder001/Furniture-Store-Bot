"""
Middleware для проверки прав администратора
"""
from typing import Any, Awaitable, Callable
from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from config import ADMIN_ID
import crud
from utils.logger import logger


class AdminCheckMiddleware(BaseMiddleware):
    """Проверка прав администратора"""
    
    async def __call__(
        self,
        handler: Callable[[Message | CallbackQuery, dict[str, Any]], Awaitable[Any]],
        event: Message | CallbackQuery,
        data: dict[str, Any]
    ) -> Any:
        user_id = event.from_user.id
        
        # Проверяем права через БД
        is_admin_user = await crud.is_admin(user_id)
        
        # Fallback на ADMIN_ID для обратной совместимости
        if not is_admin_user and user_id == ADMIN_ID:
            is_admin_user = True
        
        if not is_admin_user:
            logger.warning(f"Попытка неавторизованного доступа от user {user_id}")
            
            if isinstance(event, Message):
                await event.answer("⛔ У вас нет доступа к этой функции")
            else:
                await event.answer("⛔ У вас нет доступа", show_alert=True)
            
            return None
        
        return await handler(event, data)

