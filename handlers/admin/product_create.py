from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
import crud
from keyboards import admin as kb
from utils.states import AddProduct
from utils.logger import log_user_action
from utils.helpers import delete_messages, safe_edit_text
from utils.constants import (
    MSG_ADD_ENTER_NAME, MSG_ADD_ENTER_PRICE, MSG_ADD_ENTER_DESCRIPTION, 
    MSG_ADD_ENTER_PHOTOS, MSG_ADD_SELECT_CATEGORY, MSG_PRICE_INVALID, 
    MSG_PHOTO_RECEIVED, MSG_PRODUCT_ADDED, MSG_ADD_ENTER_COUNTRY, MSG_ADD_ENTER_SIZE
)
from utils.validators import validate_price

router = Router()

@router.callback_query(F.data == "admin_add_product")
async def add_start(cb: CallbackQuery, state: FSMContext):
    """Начало добавления товара"""
    log_user_action(cb.from_user.id, "Start adding product")
    await state.set_state(AddProduct.name)
    await safe_edit_text(cb, MSG_ADD_ENTER_NAME, reply_markup=kb.get_back_to_admin_kb())
    # Добавляем ID сообщения, которое мы только что отредактировали
    await state.update_data(message_ids_to_delete=[cb.message.message_id])

@router.message(AddProduct.name)
async def add_name(message: Message, state: FSMContext):
    """Сохранение названия и выбор категории"""
    data = await state.get_data()
    msg_ids = data.get("message_ids_to_delete", [])
    msg_ids.append(message.message_id)
    
    await state.update_data(name=message.text, message_ids_to_delete=msg_ids)
    
    parent_cats = await crud.get_parent_categories()
    markup = kb.get_categories_kb(parent_cats) if parent_cats else None
    msg = await message.answer(MSG_ADD_SELECT_CATEGORY, reply_markup=markup)
    msg_ids.append(msg.message_id)
    await state.update_data(message_ids_to_delete=msg_ids)
    await state.set_state(AddProduct.category)

@router.callback_query(AddProduct.category, F.data.startswith("select_cat_"))
async def add_cat_cb(cb: CallbackQuery, state: FSMContext):
    """Выбор категории или подкатегории"""
    category_id = int(cb.data.split("_")[-1])
    subcategories = await crud.get_subcategories(category_id)
    
    if subcategories:
        await state.update_data(parent_category_id=category_id)
        await safe_edit_text(cb, "Выберите подкатегорию:", reply_markup=kb.get_categories_kb(subcategories, parent_id=category_id))
    else:
        await state.update_data(category_id=category_id)
        msg = await cb.message.answer(MSG_ADD_ENTER_PRICE)
        data = await state.get_data()
        msg_ids = data.get("message_ids_to_delete", [])
        msg_ids.append(msg.message_id)
        await state.update_data(message_ids_to_delete=msg_ids)
        await state.set_state(AddProduct.price)
    await cb.answer()

@router.callback_query(AddProduct.category, F.data == "back_to_parent_cats")
async def back_to_parent_categories(cb: CallbackQuery, state: FSMContext):
    """Возврат к родительским категориям"""
    parent_cats = await crud.get_parent_categories()
    await safe_edit_text(cb, MSG_ADD_SELECT_CATEGORY, reply_markup=kb.get_categories_kb(parent_cats))
    await cb.answer()

@router.message(AddProduct.price)
async def add_price(message: Message, state: FSMContext):
    """Ввод цены"""
    data = await state.get_data()
    msg_ids = data.get("message_ids_to_delete", [])
    msg_ids.append(message.message_id)
    
    is_valid, price_value = validate_price(message.text)
    if not is_valid:
        error_msg = await message.answer(MSG_PRICE_INVALID)
        msg_ids.append(error_msg.message_id)
        await state.update_data(message_ids_to_delete=msg_ids)
        return
   
    await state.update_data(price=price_value)
    msg = await message.answer(MSG_ADD_ENTER_COUNTRY)
    msg_ids.append(msg.message_id)
    await state.update_data(message_ids_to_delete=msg_ids)
    await state.set_state(AddProduct.country)

@router.message(AddProduct.country)
async def add_country(message: Message, state: FSMContext):
    """Ввод страны (опционально)"""
    data = await state.get_data()
    msg_ids = data.get("message_ids_to_delete", [])
    msg_ids.append(message.message_id)
    
    # Если пользователь ввел /skip, пропускаем
    if message.text.strip().lower() != "/skip":
        await state.update_data(country=message.text)
    
    msg = await message.answer(MSG_ADD_ENTER_SIZE)
    msg_ids.append(msg.message_id)
    await state.update_data(message_ids_to_delete=msg_ids)
    await state.set_state(AddProduct.product_type)

@router.message(AddProduct.product_type)
async def add_product_type(message: Message, state: FSMContext):
    """Ввод размера/типа (опционально)"""
    data = await state.get_data()
    msg_ids = data.get("message_ids_to_delete", [])
    msg_ids.append(message.message_id)

    if message.text.strip().lower() != "/skip":
        await state.update_data(size=message.text)
    
    msg = await message.answer(MSG_ADD_ENTER_PHOTOS, reply_markup=kb.get_photo_action_kb())
    msg_ids.append(msg.message_id)
    await state.update_data(message_ids_to_delete=msg_ids, photos=[])
    await state.set_state(AddProduct.photos)


@router.callback_query(AddProduct.photos, F.data == "skip_photos")
async def skip_photos(cb: CallbackQuery, state: FSMContext):
    """Пропуск загрузки фото"""
    msg = await cb.message.answer(MSG_ADD_ENTER_DESCRIPTION)
    data = await state.get_data()
    msg_ids = data.get("message_ids_to_delete", [])
    msg_ids.append(msg.message_id)
    await state.update_data(message_ids_to_delete=msg_ids)
    await state.set_state(AddProduct.description)
    await cb.answer()

@router.message(AddProduct.photos)
async def add_photos(message: Message, state: FSMContext):
    """Загрузка фотографий"""
    data = await state.get_data()
    msg_ids = data.get("message_ids_to_delete", [])
    msg_ids.append(message.message_id)
    
    if message.photo:
        photos = data.get("photos", [])
        photos.append(message.photo[-1].file_id)
        await state.update_data(photos=photos)
        msg = await message.answer(MSG_PHOTO_RECEIVED(len(photos)) + " Отправьте еще или нажмите 'Далее'.", reply_markup=kb.get_photo_action_kb(button_text="✅ Далее"))
        msg_ids.append(msg.message_id)
    else:
        msg = await message.answer(MSG_ADD_ENTER_DESCRIPTION)
        msg_ids.append(msg.message_id)
        await state.set_state(AddProduct.description)
    await state.update_data(message_ids_to_delete=msg_ids)

@router.message(AddProduct.description)
async def add_description(message: Message, state: FSMContext):
    """Сохранение описания и создание товара"""
    await state.update_data(description=message.text)
    data = await state.get_data()
    log_user_action(message.from_user.id, f"Added product '{data.get('name')}'")
    await crud.add_product(data)
    
    msg_ids = data.get("message_ids_to_delete", [])
    msg_ids.append(message.message_id)
    await delete_messages(message.bot, message.chat.id, msg_ids)
    await message.answer(MSG_PRODUCT_ADDED, reply_markup=kb.admin_tools_menu())
    await state.clear()
