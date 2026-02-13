from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message
import crud
from keyboards import inline as kb
from utils.helpers import build_main_menu_keyboard
from utils.helpers import safe_edit_text

router = Router()

@router.message(Command("start"))
async def start(message: Message):
    """Обработчик команды /start с проверкой на админа"""
    categories = await crud.get_parent_categories()
    await message.answer(
        "🛋 *Добро пожаловать в мебельный магазин!*\n\nВыберите категорию товаров:",
        reply_markup=build_main_menu_keyboard(categories),
        parse_mode="Markdown"
    )

@router.callback_query(F.data == "main")
async def show_main_menu(cb: CallbackQuery):
    """Главное меню с динамической загрузкой категорий"""

    categories = await crud.get_parent_categories()
    await safe_edit_text(cb, "🏠 *Главное меню*\n\nВыберите категорию товаров:", reply_markup=build_main_menu_keyboard(categories))
    await cb.answer()

# Раздел "О компании"
@router.callback_query(F.data == "about")
async def about(cb: CallbackQuery):
    text = (
        "ℹ️ *О компании*\n\n"
        "Мы занимаемся мебелью более 10 лет.\n"
        "📍 Наш шоурум: г. Москва, ул. Мебельная, д. 1\n"
        "🕘 График работы: 9:00 – 18:00\n\n"
    )
    await cb.message.edit_text(text, reply_markup=kb.about_keyboard(), parse_mode="Markdown")
    await cb.answer()