from aiogram import Router, F, html
from aiogram.types import CallbackQuery, InputMediaPhoto
from aiogram.utils.keyboard import InlineKeyboardBuilder, InlineKeyboardButton
import crud
from keyboards.product import get_product_view_kb
from utils.helpers import safe_delete_message, safe_edit_text

router = Router()

async def render_product_page(cb: CallbackQuery, category_id: int, prod_index: int, photo_index: int):
    """Отрисовка страницы товара"""
    products = await crud.get_products_by_category_id(category_id)
    if not products: return await cb.answer("Товары в данной категории скоро появятся", show_alert=True)
    
    p = products[prod_index]
    # Очищаем список фото от пустых строк
    all_photos = [img.strip() for img in p.images.split(',') if img.strip()] if p.images else []
    current_photo = all_photos[photo_index] if photo_index < len(all_photos) else (all_photos[0] if all_photos else None)
    
    # Если запрашиваемый индекс фото некорректен, сбрасываем на 0
    if photo_index >= len(all_photos) and all_photos:
        photo_index = 0
    
    caption = f"📦 <b>{html.quote(p.name)}</b>\n"
    if p.price: caption += f"💰 <b>Цена:</b> {p.price} руб.\n"
    if p.country: caption += f"🌍 <b>Страна:</b> {html.quote(p.country)}\n"
    if p.size: caption += f"📏 <b>Размер:</b> {html.quote(p.size)}\n"
    if p.product_type: caption += f"📐 <b>Тип:</b> {html.quote(p.product_type)}\n"
    if p.description: caption += f"\n📝 <b>Описание:</b>\n{html.quote(p.description)}"
    
    kb_markup = get_product_view_kb(category_id, prod_index, photo_index, len(products), len(all_photos), p.id)
    
    if current_photo:
        media = InputMediaPhoto(media=current_photo, caption=caption, parse_mode="HTML")
        try:
            if cb.message.photo:
                await cb.message.edit_media(media=media, reply_markup=kb_markup)
            else:
                await safe_delete_message(cb.message)
                await cb.message.answer_photo(photo=current_photo, caption=caption, reply_markup=kb_markup, parse_mode="HTML")
        except Exception:
            # Откат к текстовому сообщению в HTML, если фото не прошло
            await safe_edit_text(cb, caption, reply_markup=kb_markup, parse_mode="HTML")
    else:
        await safe_edit_text(cb, caption, reply_markup=kb_markup, parse_mode="HTML")
    await cb.answer()

@router.callback_query(F.data.startswith("cat_"))
async def show_subcategories(cb: CallbackQuery):
    category_id = int(cb.data.split("_")[1])
    subcategories = await crud.get_subcategories(category_id)
    if not subcategories: return await render_product_page(cb, category_id, 0, 0)
    
    category = await crud.get_category_by_id(category_id)
    builder = InlineKeyboardBuilder()
    for subcat in subcategories:
        builder.row(InlineKeyboardButton(text=subcat.name, callback_data=f"subcat_{subcat.id}"))
    builder.row(InlineKeyboardButton(text="⬅️ Главное меню", callback_data="main"))
    await safe_edit_text(cb, f"📂 {category.name}\n\nВыберите подкатегорию:", reply_markup=builder.as_markup())
    await cb.answer()

@router.callback_query(F.data.startswith("subcat_") | F.data.startswith("page_") | F.data.startswith("photo_"))
async def show_products(cb: CallbackQuery):
    parts = cb.data.split("_")
    if cb.data.startswith("page_"):
        cat_id, p_idx, ph_idx = int(parts[1]), int(parts[2]), 0
    elif cb.data.startswith("photo_"):
        cat_id, p_idx, ph_idx = int(parts[1]), int(parts[2]), int(parts[3])
    else:
        cat_id, p_idx, ph_idx = int(parts[1]), 0, 0
    await render_product_page(cb, cat_id, p_idx, ph_idx)

@router.callback_query(F.data.startswith("back_to_subcat_"))
async def back_to_subcategories(cb: CallbackQuery):
    cat_id = int(cb.data.split("_")[-1])
    cat = await crud.get_category_by_id(cat_id)
    if cat and cat.parent_id:
        parent = await crud.get_category_by_id(cat.parent_id)
        subcategories = await crud.get_subcategories(cat.parent_id)
        builder = InlineKeyboardBuilder()
        for s in subcategories:
            builder.row(InlineKeyboardButton(text=s.name, callback_data=f"subcat_{s.id}"))
        builder.row(InlineKeyboardButton(text="⬅️ Главное меню", callback_data="main"))
        await safe_delete_message(cb.message)
        await cb.message.answer(f"📂 {parent.name}\n\nВыберите подкатегорию:", reply_markup=builder.as_markup())
    else:
        from handlers.user.menu import show_main_menu
        await show_main_menu(cb)
    await cb.answer()
