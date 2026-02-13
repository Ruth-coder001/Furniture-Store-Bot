from aiogram import Router, F
from aiogram.types import CallbackQuery, InputMediaPhoto
import crud
from keyboards import admin as kb
from utils.logger import log_user_action
from utils.helpers import safe_delete_message, safe_edit_text, safe_edit_media
from utils.constants import (
    MSG_SELECT_CATEGORY, MSG_CATEGORIES_NOT_FOUND, MSG_PRODUCTS_NOT_FOUND, 
    MSG_PRODUCT_NOT_FOUND, MSG_VIEW_CATEGORY, MSG_VIEW_PRODUCTS, 
    MSG_PRODUCT_DELETED, MSG_PRODUCT_DELETE_ERROR
)

router = Router()

@router.callback_query(F.data == "admin_manage_products")
async def list_categories(cb: CallbackQuery):
    """Показать список категорий для просмотра товаров"""
    log_user_action(cb.from_user.id, "View product categories")
    categories = await crud.get_parent_categories()
    if not categories: return await cb.answer(MSG_CATEGORIES_NOT_FOUND, show_alert=True)
    await safe_edit_text(cb, MSG_SELECT_CATEGORY, reply_markup=kb.get_categories_list_kb(categories))
    await cb.answer()

@router.callback_query(F.data.startswith("viewcat_"))
async def view_category_or_products(cb: CallbackQuery):
    """Показать подкатегории или товары"""
    category_id = int(cb.data.split("_")[1])
    subcategories = await crud.get_subcategories(category_id)
    category = await crud.get_category_by_id(category_id)
    
    if subcategories:
        await safe_edit_text(cb, MSG_VIEW_CATEGORY(category.name), reply_markup=kb.get_subcategories_list_kb(subcategories))
    else:
        products = await crud.get_products_by_category_id(category_id)
        if not products: return await cb.answer(MSG_PRODUCTS_NOT_FOUND, show_alert=True)
        await safe_edit_text(cb, MSG_VIEW_PRODUCTS(category.name), reply_markup=kb.get_products_management_kb(products, category_id))
    await cb.answer()

@router.callback_query(F.data.startswith("viewsubcat_"))
async def view_subcategory_products(cb: CallbackQuery):
    """Показать товары в подкатегории"""
    subcat_id = int(cb.data.split("_")[1])
    products = await crud.get_products_by_category_id(subcat_id)
    if not products: return await cb.answer(MSG_PRODUCTS_NOT_FOUND, show_alert=True)
    
    subcat = await crud.get_category_by_id(subcat_id)
    await safe_delete_message(cb.message)
    await cb.message.answer(MSG_VIEW_PRODUCTS(subcat.name), reply_markup=kb.get_products_management_kb(products, subcat_id))
    await cb.answer()

@router.callback_query(F.data.startswith("back_to_cat_"))
async def back_to_category(cb: CallbackQuery):
    """Возврат назад"""
    category_id = int(cb.data.split("_")[-1])
    category = await crud.get_category_by_id(category_id)
    await safe_delete_message(cb.message)
    
    if category.parent_id:
        parent = await crud.get_category_by_id(category.parent_id)
        subcategories = await crud.get_subcategories(category.parent_id)
        await cb.message.answer(MSG_VIEW_CATEGORY(parent.name), reply_markup=kb.get_subcategories_list_kb(subcategories))
    else:
        categories = await crud.get_parent_categories()
        await cb.message.answer(MSG_SELECT_CATEGORY, reply_markup=kb.get_categories_list_kb(categories))
    await cb.answer()

@router.callback_query(F.data.startswith("view_") | F.data.startswith("admin_view_"))
async def view_product(cb: CallbackQuery):
    """Просмотр товара с каруселью"""
    parts = cb.data.split("_")
    product_id = int(parts[2]) if cb.data.startswith("admin_view_") else int(parts[1])
    photo_idx = int(parts[3]) if cb.data.startswith("admin_view_") else 0
    
    product = await crud.get_product_by_id(product_id)
    if not product: return await cb.answer(MSG_PRODUCT_NOT_FOUND)
    
    all_photos = product.images.split(',') if product.images else []
    current_photo = all_photos[photo_idx] if all_photos else None
    
    text = f"📦 *{product.name}*\n\n💰 Цена: {product.price} руб.\n"
    if product.country:
        text += f"🌍 Страна: {product.country}\n"
    if product.product_type:
        text += f"📏 Размер: {product.product_type}\n"
    text += f"📝 {product.description or 'Описание отсутствует'}"
    
    kb_markup = kb.get_product_view_kb_for_admin(product.id, photo_idx, len(all_photos), product.category_id)
    
    if current_photo:
        media = InputMediaPhoto(media=current_photo, caption=text, parse_mode="Markdown")
        if cb.message.photo:
            await safe_edit_media(cb, media, reply_markup=kb_markup)
        else:
            await safe_delete_message(cb.message)
            await cb.message.answer_photo(photo=current_photo, caption=text, reply_markup=kb_markup, parse_mode="Markdown")
    else:
        await safe_edit_text(cb, text, reply_markup=kb_markup)
    await cb.answer()

@router.callback_query(F.data.startswith("delete_"))
async def delete_product(cb: CallbackQuery):
    """Удалить товар"""
    parts = cb.data.split("_")
    product_id, category_id = int(parts[1]), int(parts[2]) if len(parts) > 2 else None
    
    log_user_action(cb.from_user.id, f"Delete product {product_id}")
    if await crud.delete_product(product_id):
        await cb.answer(MSG_PRODUCT_DELETED, show_alert=True)
        await safe_delete_message(cb.message)
        if category_id:
            products = await crud.get_products_by_category_id(category_id)
            if products:
                category = await crud.get_category_by_id(category_id)
                await cb.message.answer(MSG_VIEW_PRODUCTS(category.name), reply_markup=kb.get_products_management_kb(products, category_id))
            else:
                categories = await crud.get_parent_categories()
                await cb.message.answer(MSG_SELECT_CATEGORY, reply_markup=kb.get_categories_list_kb(categories))
    else:
        await cb.answer(MSG_PRODUCT_DELETE_ERROR, show_alert=True)
