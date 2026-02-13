"""
Вспомогательные функции для работы с сообщениями
"""
from aiogram import Bot
from aiogram.types import InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.exceptions import TelegramBadRequest


async def delete_messages(bot: Bot, chat_id: int, message_ids: list[int]):
    """Удалить список сообщений """
    for msg_id in message_ids:
        try:
            await bot.delete_message(chat_id, msg_id)
        except Exception:
            pass


def build_main_menu_keyboard(categories: list, is_admin: bool = False):
    """ Построить клавиатуру главного меню с категориями """
    builder = InlineKeyboardBuilder()
    emoji_map = {
        "Спальная мебель": "🛏️",
        "Кухонная мебель": "🍳",
        "Мягкая мебель": "🛋️",
        "Столы и стулья": "🪑",
        "Тумбы и комоды": "📺",
        "Матрасы": "☁️",
        "Шкафы": "🚪"
    }
    
    for cat in categories:
        emoji = emoji_map.get(cat.name, "📦")
        builder.row(InlineKeyboardButton(
            text=f"{emoji} {cat.name}",
            callback_data=f"cat_{cat.id}"
        ))
    
    builder.row(InlineKeyboardButton(text="ℹ️ О компании / Контакты", callback_data="about"))
    
    return builder.as_markup()


async def safe_delete_message(message):
    """ Безопасно удалить сообщение (игнорирует ошибки) """
    try:
        await message.delete()
    except Exception:
        pass


async def safe_edit_text(cb, text, reply_markup=None, parse_mode="Markdown"):
    """Безопасно редактирует текст сообщения или отправляет новое при ошибке. Возвращает объект сообщения."""
    try:
        # Пытаемся редактировать только если это текстовое сообщение и нет фото
        if hasattr(cb, 'message') and cb.message and not cb.message.photo:
            return await cb.message.edit_text(text, reply_markup=reply_markup, parse_mode=parse_mode)
        else:
            # Если это фото или другое медиа, то edit_text не сработает - нужно удалять и слать заново
            await safe_delete_message(cb.message)
            return await cb.message.answer(text, reply_markup=reply_markup, parse_mode=parse_mode)
    except TelegramBadRequest as e:
        if "message is not modified" in str(e):
            return cb.message
        try:
            # В случае ошибки редактирования (например, сообщение слишком старое), пробуем отправить новое
            return await cb.message.answer(text, reply_markup=reply_markup, parse_mode=None)
        except Exception:
            return None
    except Exception:
        try:
            return await cb.message.answer(text, reply_markup=reply_markup, parse_mode=None)
        except Exception:
            return None

async def safe_edit_media(cb, media, reply_markup=None):
    """Безопасно редактирует медиа сообщения или отправляет новое при ошибке. Возвращает объект сообщения."""
    try:
        if hasattr(cb, 'message') and cb.message:
            return await cb.message.edit_media(media=media, reply_markup=reply_markup)
    except TelegramBadRequest as e:
        if "message is not modified" in str(e):
            return cb.message
        try:
            await safe_delete_message(cb.message)
            return await cb.message.answer_photo(photo=media.media, caption=media.caption, reply_markup=reply_markup, parse_mode="Markdown")
        except Exception:
            return None
    except Exception:
        return None
