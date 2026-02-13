"""
Управление администраторами в админ-панели
"""
from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext

import crud
from keyboards import admin as kb
from utils.states import AddAdmin
from utils.logger import log_user_action
from utils.helpers import delete_messages, safe_edit_text
from utils.constants import (
    MSG_ADMINS_LIST, MSG_NO_ADMINS, MSG_ADMIN_ADDED, MSG_ADMIN_REMOVED,
    MSG_ADMIN_EXISTS, MSG_ENTER_ADMIN_NAME, MSG_ENTER_ADMIN_ID, MSG_INVALID_USER_ID,
    MSG_CANNOT_REMOVE_SELF, MSG_ADMIN_INFO
)

router = Router()


@router.callback_query(F.data == "admin_manage_admins")
async def show_admins_list(cb: CallbackQuery):
    """Показать список администраторов"""
    log_user_action(cb.from_user.id, "View admins list")
    
    admins = await crud.get_all_admins()
    
    if not admins:
        await cb.message.edit_text(
            MSG_NO_ADMINS,
            reply_markup=kb.get_admin_actions_kb()
        )
    else:
        admins_text = MSG_ADMINS_LIST + "\n\n"
        for admin in admins:
            date_str = admin.created_at.strftime("%d.%m.%Y")
            admin_info = MSG_ADMIN_INFO(admin.username, admin.user_id, date_str)
            admins_text += admin_info + "\n\n"
        
        await cb.message.edit_text(
            admins_text,
            reply_markup=kb.get_admins_list_with_delete_kb(admins, cb.from_user.id),
            parse_mode="Markdown"
        )
    
    await cb.answer()


@router.callback_query(F.data == "admin_add_admin")
async def start_add_admin(cb: CallbackQuery, state: FSMContext):
    """Начать процесс добавления админа - сначала запрашиваем имя"""
    log_user_action(cb.from_user.id, "Start adding admin")
    
    await safe_edit_text(cb, MSG_ENTER_ADMIN_NAME)
    await state.update_data(message_ids_to_delete=[cb.message.message_id])
    await state.set_state(AddAdmin.waiting_for_name)
    await cb.answer()


@router.message(AddAdmin.waiting_for_name)
async def process_admin_name(message: Message, state: FSMContext):
    """Обработать введенное имя админа"""
    admin_name = message.text.strip()
    data = await state.get_data()
    msg_ids = data.get("message_ids_to_delete", [])
    msg_ids.append(message.message_id)

    await state.update_data(admin_name=admin_name)

    msg = await message.answer(MSG_ENTER_ADMIN_ID)
    msg_ids.append(msg.message_id)
    await state.update_data(message_ids_to_delete=msg_ids)
    await state.set_state(AddAdmin.waiting_for_user_id)


@router.message(AddAdmin.waiting_for_user_id)
async def process_admin_user_id(message: Message, state: FSMContext):
    """Обработать введенный user_id для добавления админа"""
    data = await state.get_data()
    msg_ids = data.get("message_ids_to_delete", [])
    msg_ids.append(message.message_id)

    if not message.text.isdigit():
        error_msg = await message.answer(MSG_INVALID_USER_ID)
        msg_ids.append(error_msg.message_id)
        await state.update_data(message_ids_to_delete=msg_ids)
        return
    
    new_admin_id = int(message.text)

    if await crud.is_admin(new_admin_id):
        await delete_messages(message.bot, message.chat.id, msg_ids)
        await state.clear()
        return await message.answer(MSG_ADMIN_EXISTS)

    admin_name = data.get("admin_name", None)

    try:
        await crud.add_admin(
            user_id=new_admin_id,
            username=admin_name,
            added_by=message.from_user.id
        )
        
        log_user_action(message.from_user.id, f"Added new admin {new_admin_id} with name {admin_name}")
        
        await delete_messages(message.bot, message.chat.id, msg_ids)
        await message.answer(MSG_ADMIN_ADDED, reply_markup=kb.admin_tools_menu())
    except Exception as e:
        await message.answer(f"Ошибка при добавлении админа: {e}")
    
    await state.clear()


@router.callback_query(F.data.startswith("admin_remove_"))
async def remove_admin(cb: CallbackQuery):
    """Удалить администратора"""
    try:
        admin_user_id = int(cb.data.split("_")[-1])
    except (ValueError, IndexError):
        return await cb.answer("Ошибка данных", show_alert=True)

    if admin_user_id == cb.from_user.id:
        return await cb.answer(MSG_CANNOT_REMOVE_SELF, show_alert=True)
    
    log_user_action(cb.from_user.id, f"Removed admin {admin_user_id}")
    
    success = await crud.remove_admin(admin_user_id)
    
    if success:
        await cb.answer(MSG_ADMIN_REMOVED, show_alert=True)
        await show_admins_list(cb)
    else:
        await cb.answer("Ошибка удаления админа", show_alert=True)
