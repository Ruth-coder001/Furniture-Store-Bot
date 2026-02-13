from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from utils.constants import (
    EMOJI_PLUS, EMOJI_PACKAGE, BTN_BACK, BTN_EDIT, BTN_DELETE,
    EMOJI_FOLDER, EMOJI_SUBFOLDER, BTN_EDIT_NAME, BTN_EDIT_PRICE,
    BTN_EDIT_DESCRIPTION, BTN_EDIT_PHOTOS, BTN_SAVE, BTN_CANCEL,
    BTN_MANAGE_ADMINS, BTN_ADD_ADMIN, BTN_EDIT_COUNTRY, BTN_EDIT_SIZE
)


def admin_tools_menu():
    """Главное меню админ-панели"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"{EMOJI_PLUS} Добавить товар", callback_data="admin_add_product")],
        [InlineKeyboardButton(text="📝 Управление товарами", callback_data="admin_manage_products")],
        [InlineKeyboardButton(text="📋 Список заявок", callback_data="admin_leads")],
        [InlineKeyboardButton(text=BTN_MANAGE_ADMINS, callback_data="admin_manage_admins")]
    ])


def get_categories_list_kb(categories):
    """Клавиатура со списком родительских категорий"""
    builder = InlineKeyboardBuilder()
    
    for cat in categories:
        builder.row(InlineKeyboardButton(
            text=f"{EMOJI_FOLDER} {cat.name}",
            callback_data=f"viewcat_{cat.id}"
        ))
    
    builder.row(InlineKeyboardButton(text=BTN_BACK, callback_data="back_to_admin"))
    return builder.as_markup()


def get_leads_type_selection_kb():
    """Клавиатура для выбора типа отображаемых заявок"""
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🔥 Активные", callback_data="leads_type_active"))
    builder.row(InlineKeyboardButton(text="✅ Завершенные", callback_data="leads_type_completed"))
    builder.row(InlineKeyboardButton(text=BTN_BACK, callback_data="back_to_admin"))
    return builder.as_markup()


def get_categories_list_kb_for_leads(categories, is_active: bool = True):
    """Клавиатура со списком категорий для просмотра заявок"""
    builder = InlineKeyboardBuilder()
    type_code = "active" if is_active else "completed"
    
    for cat in categories:
        builder.row(InlineKeyboardButton(
            text=f"{EMOJI_FOLDER} {cat.name}",
            callback_data=f"leads_{type_code}_cat_{cat.id}"
        ))
    
    builder.row(InlineKeyboardButton(text=BTN_BACK, callback_data="admin_leads"))
    return builder.as_markup()


def get_subcategories_list_kb(subcategories):
    """Клавиатура со списком подкатегорий для управления товарами"""
    builder = InlineKeyboardBuilder()
    
    for subcat in subcategories:
        builder.row(InlineKeyboardButton(
            text=f"{EMOJI_SUBFOLDER} {subcat.name}",
            callback_data=f"viewsubcat_{subcat.id}"
        ))
    
    builder.row(InlineKeyboardButton(text=BTN_BACK, callback_data="admin_manage_products"))
    return builder.as_markup()


def get_categories_kb(categories, parent_id=None):
    """Клавиатура категорий (используется при добавлении товара)"""
    builder = InlineKeyboardBuilder()
    for cat in categories:
        builder.button(text=str(cat.name), callback_data=f"select_cat_{cat.id}")
    
    builder.adjust(2)
    if parent_id is not None:
        builder.row(InlineKeyboardButton(text=BTN_BACK, callback_data="back_to_parent_cats"))
    else:
        builder.row(InlineKeyboardButton(text=BTN_BACK, callback_data="back_to_admin"))
    
    return builder.as_markup()


def get_products_management_kb(products, category_id=None):
    """Список товаров с быстрым доступом к удалению и просмотру"""
    builder = InlineKeyboardBuilder()
    for p in products:
        builder.row(InlineKeyboardButton(text=f"{EMOJI_PACKAGE} {p.name}", callback_data=f"view_{p.id}"))
    if category_id:
        builder.row(InlineKeyboardButton(text=BTN_BACK, callback_data=f"back_to_cat_{category_id}"))
    else:
        builder.row(InlineKeyboardButton(text="⬅️ Назад в меню", callback_data="back_to_admin"))
    
    return builder.as_markup()


def get_product_edit_kb():
    """Клавиатура для редактирования товара"""
    builder = InlineKeyboardBuilder()
    
    builder.row(InlineKeyboardButton(text=BTN_EDIT_NAME, callback_data="edit_field_name"))
    builder.row(InlineKeyboardButton(text=BTN_EDIT_PRICE, callback_data="edit_field_price"))
    builder.row(InlineKeyboardButton(text=BTN_EDIT_COUNTRY, callback_data="edit_field_country"))
    builder.row(InlineKeyboardButton(text=BTN_EDIT_SIZE, callback_data="edit_field_product_type"))
    builder.row(InlineKeyboardButton(text=BTN_EDIT_DESCRIPTION, callback_data="edit_field_description"))
    builder.row(InlineKeyboardButton(text=BTN_EDIT_PHOTOS, callback_data="edit_field_photos"))
    builder.row(InlineKeyboardButton(text=BTN_SAVE, callback_data="edit_save"))
    builder.row(InlineKeyboardButton(text=BTN_CANCEL, callback_data="edit_cancel"))
    builder.row(InlineKeyboardButton(text=BTN_BACK, callback_data="edit_back"))
    
    return builder.as_markup()


def get_photo_action_kb(button_text: str = "⏭️ Пропустить фото", callback_data: str = "skip_photos"):
    """
    Клавиатура с кнопкой действия для фотографий (Пропустить, Далее и т.д.)
    """
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text=button_text, callback_data=callback_data))
    return builder.as_markup()


def get_photo_edit_management_kb(photos_count: int):
    """
    Клавиатура для управления фотографиями при редактировании.
    Позволяет удалить все фото или перейти к завершению редактирования.
    """
    builder = InlineKeyboardBuilder()
    
    if photos_count > 0:
        builder.row(InlineKeyboardButton(text="🗑 Удалить все фотографии", callback_data="edit_photos_delete_all"))
        for i in range(photos_count):
            builder.button(text=f"🗑 Фото {i+1}", callback_data=f"edit_photo_del_{i}")
        builder.adjust(1, 2)
    
    builder.row(InlineKeyboardButton(text="✅ Готово / Пропустить", callback_data="skip_photos"))
    builder.row(InlineKeyboardButton(text=BTN_CANCEL, callback_data="edit_cancel"))
    
    return builder.as_markup()


def get_admin_actions_kb():
    """Клавиатура для действий с админами"""
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text=BTN_ADD_ADMIN, callback_data="admin_add_admin"))
    builder.row(InlineKeyboardButton(text=BTN_BACK, callback_data="back_to_admin"))
    return builder.as_markup()


def get_admins_list_with_delete_kb(admins, current_user_id):
    """Клавиатура для списка админов с кнопками удаления"""
    builder = InlineKeyboardBuilder()
    
    for admin in admins:
        if admin.user_id != current_user_id:
            builder.row(
                InlineKeyboardButton(
                    text=f"🗑 Удалить {admin.username or admin.user_id}",
                    callback_data=f"admin_remove_{admin.user_id}"
                )
            )
    
    builder.row(InlineKeyboardButton(text=BTN_ADD_ADMIN, callback_data="admin_add_admin"))
    builder.row(InlineKeyboardButton(text=BTN_BACK, callback_data="back_to_admin"))
    return builder.as_markup()



def get_subcategories_list_kb_for_leads(subcategories, parent_id, is_active: bool = True):
    """Клавиатура со списком подкатегорий для заявок"""
    builder = InlineKeyboardBuilder()
    type_code = "active" if is_active else "completed"
    
    for subcat in subcategories:
        builder.row(InlineKeyboardButton(
            text=f"{EMOJI_SUBFOLDER} {subcat.name}",
            callback_data=f"leads_{type_code}_cat_{subcat.id}"
        ))
    
    back_data = f"leads_type_{type_code}"
    builder.row(InlineKeyboardButton(text=BTN_BACK, callback_data=back_data))
    return builder.as_markup()


def get_leads_nav_kb(leads, current_cat_id: int, back_to: str, is_active: bool = True):
    """Клавиатура для выбора заявки из списка"""
    builder = InlineKeyboardBuilder()
    type_char = "A" if is_active else "C"
    
    # Кодируем тип и уровень возврата в back_code
    # По умолчанию возвращаем в корень заявок (R)
    back_code = "R"
    if "cat_" in back_to:
        back_code = f"C{back_to.split('_')[-1]}"
    elif "product_" in back_to:
        back_code = f"P{back_to.split('_')[-1]}"

    for lead in leads:
        builder.button(
            text=f"📄 #{lead.id} {lead.client_name[:10]}",
            callback_data=f"lead_view_{lead.id}_{current_cat_id}_{type_char}{back_code}"
        )
    
    builder.adjust(1)
    builder.row(InlineKeyboardButton(text=BTN_BACK, callback_data=back_to))
    return builder.as_markup()


def get_products_list_kb_for_leads(products_data, back_callback: str = "admin_leads", is_active: bool = True):
    """ Клавиатура со списком товаров для заявок с количеством активных заявок """
    builder = InlineKeyboardBuilder()
    type_code = "active" if is_active else "completed"
    
    for product_id, product_name, leads_count in products_data:
        builder.row(InlineKeyboardButton(
            text=f"{EMOJI_PACKAGE} {product_name} ({leads_count})",
            callback_data=f"leads_{type_code}_product_{product_id}"
        ))
    
    builder.row(InlineKeyboardButton(text=BTN_BACK, callback_data=back_callback))
    return builder.as_markup()


def get_product_view_kb_for_admin(product_id: int, photo_idx: int, total_photos: int, category_id: int):
    """Клавиатура для просмотра товара админом с каруселью фотографий """
    builder = InlineKeyboardBuilder()
    if total_photos > 1:
        nav_buttons = []
        if photo_idx > 0:
            nav_buttons.append(InlineKeyboardButton(
                text="◀️",
                callback_data=f"admin_view_{product_id}_{photo_idx - 1}"
            ))
        else:
            nav_buttons.append(InlineKeyboardButton(text="·", callback_data="noop"))

        nav_buttons.append(InlineKeyboardButton(
            text=f"📸 {photo_idx + 1}/{total_photos}",
            callback_data="noop"
        ))
        if photo_idx < total_photos - 1:
            nav_buttons.append(InlineKeyboardButton(
                text="▶️",
                callback_data=f"admin_view_{product_id}_{photo_idx + 1}"
            ))
        else:
            nav_buttons.append(InlineKeyboardButton(text="·", callback_data="noop"))
        
        builder.row(*nav_buttons)

    builder.row(
        InlineKeyboardButton(text="✏️ Редактировать", callback_data=f"edit_{product_id}"),
        InlineKeyboardButton(text="🗑 Удалить", callback_data=f"delete_{product_id}_{category_id}")
    )
    builder.row(InlineKeyboardButton(text=BTN_BACK, callback_data=f"back_to_cat_{category_id}"))
    
    return builder.as_markup()


def get_back_to_admin_kb():
    """Клавиатура с одной кнопкой 'Назад' в админ-панель"""
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text=BTN_BACK, callback_data="back_to_admin"))
    return builder.as_markup()

