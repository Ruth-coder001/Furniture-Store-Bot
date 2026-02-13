from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
import crud
from keyboards import admin as kb
from utils.states import EditProduct
from utils.logger import log_user_action
from utils.helpers import delete_messages, safe_edit_text, safe_delete_message
from utils.constants import (
    MSG_EDIT_PRODUCT, MSG_EDIT_SELECT_FIELD, MSG_PRODUCT_NOT_FOUND,
    MSG_EDIT_CANCELLED, MSG_EDIT_NO_CHANGES, MSG_EDIT_SAVED,
    MSG_ENTER_NAME, MSG_ENTER_PRICE, MSG_ENTER_DESCRIPTION, MSG_ENTER_PHOTOS,
    MSG_PRICE_INVALID, MSG_PHOTO_RECEIVED, MSG_PHOTO_READY, MSG_NO_PHOTOS,
    MSG_FIELD_READY, FIELD_NAME, FIELD_PRICE, FIELD_DESCRIPTION,
    MSG_VIEW_PRODUCTS, MSG_SELECT_CATEGORY, MSG_ENTER_COUNTRY, MSG_ENTER_SIZE,
    FIELD_COUNTRY, FIELD_SIZE
)
from utils.validators import validate_price

router = Router()

@router.callback_query(F.data.regexp(r"^edit_\d+$"))
async def edit_product(cb: CallbackQuery, state: FSMContext):
    product_id = int(cb.data.split("_")[1])
    product = await crud.get_product_by_id(product_id)
    if not product: return await cb.answer(MSG_PRODUCT_NOT_FOUND, show_alert=True)
    
    log_user_action(cb.from_user.id, f"Edit product {product_id}")
    await state.update_data(edit_product_id=product_id, edit_category_id=product.category_id, changes={})
    await safe_edit_text(cb, f"{MSG_EDIT_PRODUCT}\n*{product.name}*\n\n{MSG_EDIT_SELECT_FIELD}", reply_markup=kb.get_product_edit_kb())
    await cb.answer()

@router.callback_query(F.data.startswith("edit_field_"))
async def edit_field_selected(cb: CallbackQuery, state: FSMContext):
    """
    Обработчик выбора поля для редактирования.
    Если выбрано 'photos', подгружает текущие фото товара в состояние.
    """
    field = cb.data.replace("edit_field_", "")
    data = await state.get_data()
    
    # Удаляем старые сообщения если они были от предыдущего поля
    old_msg_ids = data.get("message_ids_to_delete", [])
    if old_msg_ids:
        await delete_messages(cb.message.bot, cb.message.chat.id, old_msg_ids)
    
    await state.update_data(edit_field=field, message_ids_to_delete=[])
    
    msgs = {
        "name": MSG_ENTER_NAME, 
        "price": MSG_ENTER_PRICE, 
        "description": MSG_ENTER_DESCRIPTION, 
        "photos": MSG_ENTER_PHOTOS,
        "country": MSG_ENTER_COUNTRY,
        "product_type": MSG_ENTER_SIZE
    }
    
    text = msgs.get(field)
    reply_markup = None
    
    if field == "photos":
        # Подгружаем текущие фото товара, если они есть
        product_id = data.get("edit_product_id")
        product = await crud.get_product_by_id(product_id)
        current_photos = product.images.split(',') if product.images else []
        await state.update_data(edit_photos=current_photos)
        
        photos_count = len(current_photos)
        text = f"{MSG_ENTER_PHOTOS}\n\nСейчас фотографий: {photos_count}"
        reply_markup = kb.get_photo_edit_management_kb(photos_count)

    msg = await cb.message.answer(text, reply_markup=reply_markup)
    await state.update_data(message_ids_to_delete=[msg.message_id])
    await state.set_state(EditProduct.new_value)
    await cb.answer()

@router.callback_query(F.data == "edit_back")
async def edit_back(cb: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    category_id = data.get("edit_category_id")
    await delete_messages(cb.message.bot, cb.message.chat.id, data.get("message_ids_to_delete", []))
    await state.clear()
    
    if category_id:
        products = await crud.get_products_by_category_id(category_id)
        category = await crud.get_category_by_id(category_id)
        await safe_delete_message(cb.message)
        await cb.message.answer(MSG_VIEW_PRODUCTS(category.name), reply_markup=kb.get_products_management_kb(products, category_id))
    else:
        categories = await crud.get_parent_categories()
        await safe_delete_message(cb.message)
        await cb.message.answer(MSG_SELECT_CATEGORY, reply_markup=kb.get_categories_list_kb(categories))
    await cb.answer()

@router.callback_query(F.data == "edit_cancel")
async def edit_cancel(cb: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    await delete_messages(cb.message.bot, cb.message.chat.id, data.get("message_ids_to_delete", []))
    await state.clear()
    await cb.message.answer(MSG_EDIT_CANCELLED)
    await cb.answer()

@router.callback_query(EditProduct.new_value, F.data == "skip_photos")
async def skip_photos_edit(cb: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    photos, changes, msg_ids = data.get("edit_photos", []), data.get("changes", {}), data.get("message_ids_to_delete", [])
    
    if photos:
        changes["images"] = ','.join(photos)
        msg_txt = MSG_PHOTO_READY
    else:
        msg_txt = MSG_NO_PHOTOS
        
    await state.update_data(changes=changes)
    await state.set_state(None)
    msg = await cb.message.answer(msg_txt)
    msg_ids.append(msg.message_id)
    await state.update_data(message_ids_to_delete=msg_ids)
    await cb.answer()

@router.callback_query(F.data == "edit_save")
async def edit_save(cb: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    product_id, changes = data.get("edit_product_id"), data.get("changes", {})
    if not changes: return await cb.answer(MSG_EDIT_NO_CHANGES, show_alert=True)
    
    log_user_action(cb.from_user.id, f"Saved product {product_id}")
    await crud.update_product(product_id, changes)
    await delete_messages(cb.message.bot, cb.message.chat.id, data.get("message_ids_to_delete", []))
    await state.clear()
    await cb.message.answer(MSG_EDIT_SAVED)
    await cb.answer()

@router.callback_query(EditProduct.new_value, F.data == "edit_photos_delete_all")
async def edit_photos_delete_all(cb: CallbackQuery, state: FSMContext):
    """Удаляет все фотографии из текущего сеанса редактирования."""
    await state.update_data(edit_photos=[])
    await cb.message.edit_text(
        f"{MSG_ENTER_PHOTOS}\n\nВсе фотографии удалены. Можете отправить новые или нажать 'Готово'.",
        reply_markup=kb.get_photo_edit_management_kb(0)
    )
    await cb.answer("Все фото удалены")

@router.callback_query(EditProduct.new_value, F.data.startswith("edit_photo_del_"))
async def edit_photo_delete_one(cb: CallbackQuery, state: FSMContext):
    """Удаляет конкретную фотографию по её индексу."""
    idx = int(cb.data.replace("edit_photo_del_", ""))
    data = await state.get_data()
    photos = data.get("edit_photos", [])
    
    if 0 <= idx < len(photos):
        photos.pop(idx)
        await state.update_data(edit_photos=photos)
        await cb.message.edit_text(
            f"{MSG_ENTER_PHOTOS}\n\nФотография удалена. Осталось: {len(photos)}",
            reply_markup=kb.get_photo_edit_management_kb(len(photos))
        )
        await cb.answer("Фото удалено")
    else:
        await cb.answer("Ошибка: фото не найдено", show_alert=True)

@router.message(EditProduct.new_value)
async def edit_save_value(message: Message, state: FSMContext):
    """
    Обработчик текстовых сообщений и фотографий в режиме редактирования.
    Если пришло фото — добавляет его в список и обновляет меню управления.
    """
    data = await state.get_data()
    product_id, field, changes, msg_ids = data.get("edit_product_id"), data.get("edit_field"), data.get("changes", {}), data.get("message_ids_to_delete", [])
    msg_ids.append(message.message_id)
    
    if field == "photos" and message.photo:
        photos = data.get("edit_photos", [])
        photos.append(message.photo[-1].file_id)
        await state.update_data(edit_photos=photos)
        
        # Обновляем сообщение с клавиатурой управления фото, если оно есть
        if msg_ids:
            # Пытаемся найти последнее сообщение бота с кнопками
            bot_msg_id = msg_ids[0] # Обычно это сообщение с инструкцией
            try:
                await message.bot.edit_message_text(
                    chat_id=message.chat.id,
                    message_id=bot_msg_id,
                    text=f"{MSG_ENTER_PHOTOS}\n\nФотография добавлена! Всего: {len(photos)}",
                    reply_markup=kb.get_photo_edit_management_kb(len(photos))
                )
            except Exception:
                # Если не удалось отредактировать (например, сообщение удалено), отправим новое
                new_msg = await message.answer(
                    f"{MSG_ENTER_PHOTOS}\n\nФотография добавлена! Всего: {len(photos)}",
                    reply_markup=kb.get_photo_edit_management_kb(len(photos))
                )
                msg_ids[0] = new_msg.message_id # Заменяем старое ID на новое для чистоты

        await state.update_data(message_ids_to_delete=msg_ids)
        return

    if field == "price":
        is_valid, price_value = validate_price(message.text)
        if not is_valid:
            error_msg = await message.answer(MSG_PRICE_INVALID)
            msg_ids.append(error_msg.message_id)
            await state.update_data(message_ids_to_delete=msg_ids)
            return
        changes["price"] = price_value
    elif field == "name": changes["name"] = message.text
    elif field == "description": changes["description"] = message.text
    elif field == "country": changes["country"] = message.text
    elif field == "product_type": changes["product_type"] = message.text
    elif field == "photos":
        photos = data.get("edit_photos", [])
        # Фотографии сохраняются как строка через запятую
        changes["images"] = ','.join(photos) if photos else ""
    
    await state.update_data(changes=changes, message_ids_to_delete=msg_ids)
    await state.set_state(None)
    
    field_name = {
        "name": FIELD_NAME, 
        "price": FIELD_PRICE, 
        "description": FIELD_DESCRIPTION,
        "country": FIELD_COUNTRY,
        "product_type": FIELD_SIZE
    }.get(field, 'Поле')
    msg = await message.answer(MSG_FIELD_READY(field_name))
    msg_ids.append(msg.message_id)
    await state.update_data(message_ids_to_delete=msg_ids)
