from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton
from utils.constants import (
    BTN_ORDER, EMOJI_ARROW_LEFT, EMOJI_ARROW_RIGHT, BTN_BACK
)


def get_product_view_kb(category_val, prod_idx, photo_idx, total_prods, total_photos, product_id):
    """
    Клавиатура для просмотра товара согласно ТЗ
    """
    from config import MANAGER_USERNAME
    builder = InlineKeyboardBuilder()
    
    # 1. Задать вопрос (открыть чат)
    builder.row(InlineKeyboardButton(
        text="💬 Задать вопрос", 
        url=f"https://t.me/{MANAGER_USERNAME.lstrip('@')}"
    ))
    
    # 2. Оформить заказ (мини-форма)
    builder.row(InlineKeyboardButton(text=BTN_ORDER, callback_data=f"order_{product_id}"))
    
    # 3. Заказать консультацию (оставить телефон)
    builder.row(InlineKeyboardButton(text="📞 Заказать консультацию", callback_data=f"consult_{product_id}"))
    
    # Навигация по фото
    if total_photos > 1:
        prev_photo = (photo_idx - 1) % total_photos
        next_photo = (photo_idx + 1) % total_photos
        builder.row(
            InlineKeyboardButton(text=f"{EMOJI_ARROW_LEFT} Фото", callback_data=f"photo_{category_val}_{prod_idx}_{prev_photo}"),
            InlineKeyboardButton(text=f"{photo_idx + 1}/{total_photos}", callback_data="noop"),
            InlineKeyboardButton(text=f"Фото {EMOJI_ARROW_RIGHT}", callback_data=f"photo_{category_val}_{prod_idx}_{next_photo}")
        )
    
    # Навигация по товарам
    if total_prods > 1:
        prev_prod = (prod_idx - 1) % total_prods
        next_prod = (prod_idx + 1) % total_prods
        builder.row(
            InlineKeyboardButton(text="⏪ Пред. товар", callback_data=f"page_{category_val}_{prev_prod}"),
            InlineKeyboardButton(text="След. товар ⏩", callback_data=f"page_{category_val}_{next_prod}")
        )
    
    # 4. Назад (вернуться к категориям)
    builder.row(InlineKeyboardButton(text=BTN_BACK, callback_data=f"back_to_subcat_{category_val}"))
    
    return builder.as_markup()
