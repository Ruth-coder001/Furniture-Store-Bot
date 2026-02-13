from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.exceptions import TelegramBadRequest
from aiogram.utils.markdown import hbold

from keyboards import admin as kb

router = Router()

async def refresh_admin_menu(event, text=None):
    username = event.from_user.username or event.from_user.full_name
    if not text:
        text = f"👤 Админ {hbold(username)}, добро пожаловать!"
    
    reply_markup = kb.admin_tools_menu()
    if isinstance(event, CallbackQuery):
        try:
            await event.message.edit_text(text, reply_markup=reply_markup, parse_mode="HTML")
        except Exception:
            await event.message.delete()
            await event.message.answer(text, reply_markup=reply_markup, parse_mode="HTML")
    else:
        await event.answer(text, reply_markup=reply_markup, parse_mode="HTML")

@router.message(Command("admin"))
async def show_admin_menu(message: Message):
    """Показать админ-панель (проверка прав в Middleware)"""
    await refresh_admin_menu(message)



@router.callback_query(F.data == "back_to_admin")
async def back_to_admin(cb: CallbackQuery, state: FSMContext):
    """Вернуться в админ-панель (проверка прав в Middleware)"""
    await state.clear()
    await refresh_admin_menu(cb)
    await cb.answer()