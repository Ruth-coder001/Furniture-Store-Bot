from aiogram.types import InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder


def about_keyboard():
	builder = InlineKeyboardBuilder()
	builder.row(InlineKeyboardButton(text="⬅️ Назад", callback_data="main"))
	return builder.as_markup()


def main_menu_keyboard():
	"""Простая клавиатура с кнопкой возврата в главное меню"""
	builder = InlineKeyboardBuilder()
	builder.row(InlineKeyboardButton(text="🏠 Главное меню", callback_data="main"))
	return builder.as_markup()

def get_form_nav_kb(back_callback: str):
	"""Клавиатура для форм с кнопками Назад и Главное меню"""
	builder = InlineKeyboardBuilder()
	builder.row(InlineKeyboardButton(text="⬅️ Назад", callback_data=back_callback))
	builder.row(InlineKeyboardButton(text="🏠 Главное меню", callback_data="main"))
	return builder.as_markup()
