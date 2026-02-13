from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder
import crud
from utils.logger import log_user_action
from utils.constants import (
    EMOJI_CHECKMARK, EMOJI_USER, EMOJI_PHONE, EMOJI_PACKAGE, BTN_BACK,
    MSG_SELECT_LEADS_CATEGORY, MSG_CATEGORIES_NOT_FOUND,
    MSG_LEADS_IN_CATEGORY, MSG_LEADS_NOT_FOUND
)
from utils.helpers import safe_edit_text
from keyboards import admin as kb


router = Router()

def get_lead_manage_kb(lead_id: int, user_id: int, current_cat_id: int = None, parent_code: str = "R") -> InlineKeyboardMarkup:
    """Клавиатура для управления заявкой"""
    builder = InlineKeyboardBuilder()

    cat_id = current_cat_id or 0
    builder.row(InlineKeyboardButton(text="💬 Написать", url=f"tg://user?id={user_id}"))

    builder.row(
        InlineKeyboardButton(text="🆗 Принять", callback_data=f"status_process_{lead_id}_{cat_id}_{parent_code}"),
        InlineKeyboardButton(text=f"{EMOJI_CHECKMARK} Завершить", callback_data=f"status_done_{lead_id}_{cat_id}_{parent_code}")
    )

    back_to_list = f"leads_cat_{current_cat_id}" if current_cat_id else "admin_leads"
    builder.row(InlineKeyboardButton(text=BTN_BACK, callback_data=back_to_list))
    return builder.as_markup()

@router.callback_query(F.data == "admin_leads")
async def show_leads_selection(cb: CallbackQuery):
    """Выбор типа заявок: Активные или Завершенные"""
    log_user_action(cb.from_user.id, "Select leads type")
    await safe_edit_text(cb, "📋 Выберите тип заявок для просмотра:", reply_markup=kb.get_leads_type_selection_kb())
    await cb.answer()

@router.callback_query(F.data.startswith("leads_type_"))
async def show_leads_categories_by_type(cb: CallbackQuery):
    """Показать категории для активных или завершенных заявок"""
    is_active = "active" in cb.data
    log_user_action(cb.from_user.id, f"View {'active' if is_active else 'completed'} leads categories")

    categories = await crud.get_parent_categories()
    if not categories:
        return await cb.answer(MSG_CATEGORIES_NOT_FOUND, show_alert=True)
    
    await safe_edit_text(cb, MSG_SELECT_LEADS_CATEGORY, reply_markup=kb.get_categories_list_kb_for_leads(categories, is_active))
    await cb.answer()

@router.callback_query(F.data.startswith("leads_active_cat_") | F.data.startswith("leads_completed_cat_"))
async def show_leads_by_category(cb: CallbackQuery):
    """Показать список заявок для категории"""
    parts = cb.data.split("_")
    is_active = parts[1] == "active"
    category_id = int(parts[-1])
    
    category = await crud.get_category_by_id(category_id)
    if not category: return await cb.answer("Категория не найдена", show_alert=True)

    subcategories = await crud.get_subcategories(category_id)
    if subcategories:
        await safe_edit_text(cb, f"📂 {category.name}\n\nВыберите подкатегорию:", 
                             reply_markup=kb.get_subcategories_list_kb_for_leads(subcategories, category_id, is_active))
    else:
        if is_active:
            products_data = await crud.get_products_with_active_leads_in_category(category_id)
        else:
            products_data = await crud.get_products_with_completed_leads_in_category(category_id)

        """Логика возврата: к родителю или к выбору типа"""
        back_to = f"leads_{'active' if is_active else 'completed'}_cat_{category.parent_id}" if category.parent_id else f"leads_type_{'active' if is_active else 'completed'}"
        
        if not products_data:
            leads = await crud.get_active_leads_by_category(category_id) if is_active else await crud.get_completed_leads_by_category(category_id)
            if not leads:
                builder = InlineKeyboardBuilder()
                builder.row(InlineKeyboardButton(text=BTN_BACK, callback_data=back_to))
                return await safe_edit_text(cb, f"📂 {category.name}\n\n{MSG_LEADS_NOT_FOUND}", reply_markup=builder.as_markup())
            
            await safe_edit_text(cb, MSG_LEADS_IN_CATEGORY(category.name), 
                                 reply_markup=kb.get_leads_nav_kb(leads[:10], category_id, back_to, is_active))
        else:
            await safe_edit_text(cb, f"📦 {category.name}\n\nВыберите товар:",
                                 reply_markup=kb.get_products_list_kb_for_leads(products_data, back_to, is_active))
    await cb.answer()

@router.callback_query(F.data.startswith("leads_active_product_") | F.data.startswith("leads_completed_product_"))
async def show_leads_by_product(cb: CallbackQuery):
    """Показать список заявок по товару"""
    parts = cb.data.split("_")
    is_active = parts[1] == "active"
    product_id = int(parts[-1])
    
    product = await crud.get_product_by_id(product_id)
    if is_active:
        leads = await crud.get_active_leads_by_product(product_id)
    else:
        leads = await crud.get_completed_leads_by_product(product_id)
    
    back_to = f"leads_{'active' if is_active else 'completed'}_cat_{product.category_id}" if product else "admin_leads"

    if not leads:
        builder = InlineKeyboardBuilder()
        builder.row(InlineKeyboardButton(text=BTN_BACK, callback_data=back_to))
        return await safe_edit_text(cb, f"📦 {product.name if product else 'Товар'}\n\nЗаявок не найдено", reply_markup=builder.as_markup())
    
    await safe_edit_text(cb, f"📦 Заявки: {product.name if product else 'Товар'}", 
                         reply_markup=kb.get_leads_nav_kb(leads[:10], product.category_id if product else 0, back_to, is_active))
    await cb.answer()

@router.callback_query(F.data.startswith("lead_view_"))
async def view_lead_detail(cb: CallbackQuery):
    """Детали заявки"""
    parts = cb.data.split("_")
    lead_id = int(parts[2])
    cat_id = int(parts[3])
    back_code = parts[4] 
    
    lead = await crud.get_lead_by_id(lead_id)
    if not lead: return await cb.answer("Заявка не найдена", show_alert=True)
    
    text = (
        f"📄 **Заявка №{lead.id}**\n"
        f"{EMOJI_USER} Клиент: [{lead.client_name}](tg://user?id={lead.user_id})\n"
        f"{EMOJI_PHONE} Тел: `{lead.client_phone}`\n"
        f"{EMOJI_PACKAGE} Товар: {lead.product.name if lead.product else 'Консультация'}\n"
        f"💬 Коммент: {lead.comment or 'нет'}\n"
        f"🚥 Статус: **{lead.status.upper()}**"
    )

    """Клавиатура управления (добавляем кнопки статуса только для активных)"""
    is_active = back_code.startswith("A")
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="💬 Написать", url=f"tg://user?id={lead.user_id}"))

    if is_active and lead.status != 'завершен':
        builder.row(
            InlineKeyboardButton(text="🆗 Принять", callback_data=f"status_process_{lead_id}_{cat_id}_{back_code}"),
            InlineKeyboardButton(text=f"{EMOJI_CHECKMARK} Завершить", callback_data=f"status_done_{lead_id}_{cat_id}_{back_code}")
        )
    
    """ Логика кнопки Назад"""
    type_code = "active" if is_active else "completed"
    code_body = back_code[1:]
    
    if code_body == "R":
        back_data = f"leads_type_{type_code}"
    elif code_body.startswith("C"):
        back_data = f"leads_{type_code}_cat_{code_body[1:]}"
    elif code_body.startswith("P"):
        back_data = f"leads_{type_code}_product_{code_body[1:]}"
    else:
        back_data = "admin_leads"

    builder.row(InlineKeyboardButton(text=BTN_BACK, callback_data=back_data))
    await safe_edit_text(cb, text, reply_markup=builder.as_markup())
    await cb.answer()

@router.callback_query(F.data.startswith("status_"))
async def change_status(cb: CallbackQuery):
    """Изменить статус заявки"""
    parts = cb.data.split("_")
    action, lead_id = parts[1], int(parts[2])
    category_id = int(parts[3]) if parts[3] != '0' else None
    bt_code = parts[4] # Напр: ACA14

    status_map = {"process": "в работе", "cancel": "отклонен", "done": "завершен"}
    new_status = status_map.get(action)
    
    if await crud.update_lead_status(lead_id, new_status):
        lead = await crud.get_lead_by_id(lead_id)
        if lead:
            try: await cb.bot.send_message(chat_id=lead.user_id, text=f"📢 Статус вашей заявки №{lead_id} изменен на: ***{new_status}***", parse_mode="Markdown")
            except Exception: pass
        
        new_text = f"{cb.message.text.split('🚥')[0]}🚥 Статус: {new_status.upper()}\n\n✅ Успешно обновлено!"
        
        builder = InlineKeyboardBuilder()
        if lead:
            builder.row(InlineKeyboardButton(text="💬 Написать", url=f"tg://user?id={lead.user_id}"))

        # Кнопка возврата
        is_active = bt_code.startswith("A")
        type_code = "active" if is_active else "completed"
        code_body = bt_code[1:]

        if code_body == "R":
            back_data = f"leads_type_{type_code}"
        elif code_body.startswith("C"):
            back_data = f"leads_{type_code}_cat_{code_body[1:]}"
        elif code_body.startswith("P"):
            back_data = f"leads_{type_code}_product_{code_body[1:]}"
        else:
            back_data = "admin_leads"

        builder.row(InlineKeyboardButton(text=BTN_BACK, callback_data=back_data))
        await safe_edit_text(cb, new_text, reply_markup=builder.as_markup())
        await cb.answer(f"Статус обновлен")
    else:
        await cb.answer("Ошибка при обновлении статуса", show_alert=True)
