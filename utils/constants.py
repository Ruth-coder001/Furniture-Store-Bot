"""
Константы и текстовые сообщения для бота
"""

# ====== ЭМОДЗИ ======
EMOJI_PACKAGE = "📦"
EMOJI_FOLDER = "📂"
EMOJI_SUBFOLDER = "📁"
EMOJI_ARROW_BACK = "⬅️"
EMOJI_ARROW_LEFT = "⏪"
EMOJI_ARROW_RIGHT = "⏩"
EMOJI_CHECKMARK = "✅"
EMOJI_CROSS = "❌"
EMOJI_EDIT = "✏️"
EMOJI_DELETE = "🗑"
EMOJI_MONEY = "💰"
EMOJI_PHOTO = "📸"
EMOJI_DESCRIPTION = "📝"
EMOJI_SAVE = "💾"
EMOJI_PHONE = "📞"
EMOJI_USER = "👤"
EMOJI_CART = "🛒"
EMOJI_PLUS = "➕"


# ====== ТЕКСТЫ КНОПОК ======
BTN_BACK = f"{EMOJI_ARROW_BACK} Назад"

BTN_CANCEL = f"{EMOJI_CROSS} Отмена"
BTN_SAVE = f"{EMOJI_SAVE} Сохранить изменения"
BTN_ORDER = f"{EMOJI_CART} Оформить заказ"

# Админ кнопки
BTN_EDIT = f"{EMOJI_EDIT} Изм."
BTN_DELETE = f"{EMOJI_DELETE} Удл."

BTN_EDIT_NAME = f"{EMOJI_EDIT} Название"
BTN_EDIT_PRICE = f"{EMOJI_MONEY} Цена"
BTN_EDIT_COUNTRY = "🌍 Страна"
BTN_EDIT_SIZE = "📏 Размер"
BTN_EDIT_DESCRIPTION = f"{EMOJI_DESCRIPTION} Описание"
BTN_EDIT_PHOTOS = f"{EMOJI_PHOTO} Фотографии"

# ====== СООБЩЕНИЯ ======
# Общие


# Категории
MSG_SELECT_CATEGORY = f"{EMOJI_FOLDER} Выберите категорию:"
MSG_SELECT_SUBCATEGORY = f"{EMOJI_SUBFOLDER} Выберите подкатегорию:"
MSG_CATEGORIES_NOT_FOUND = "Категории не найдены."


# Товары

MSG_PRODUCTS_NOT_FOUND = "Товары не найдены."
MSG_PRODUCT_NOT_FOUND = "Товар не найден!"
MSG_PRODUCT_DELETED = f"{EMOJI_CHECKMARK} Удалено"
MSG_PRODUCT_DELETE_ERROR = "Ошибка удаления"
MSG_PRODUCT_ADDED = f"{EMOJI_CHECKMARK} Товар добавлен!"


# Просмотр товаров
def MSG_VIEW_CATEGORY(name: str) -> str:
    return f"{EMOJI_FOLDER} {name}\n\nВыберите подкатегорию:"


def MSG_VIEW_PRODUCTS(name: str) -> str:
    return f"{EMOJI_PACKAGE} {name}\n\nТовары:"


# Редактирование
MSG_EDIT_PRODUCT = f"{EMOJI_PACKAGE} Редактирование товара:"
MSG_EDIT_SELECT_FIELD = "Выберите что хотите изменить:"
MSG_EDIT_CANCELLED = f"{EMOJI_CROSS} Редактирование отменено"
MSG_EDIT_NO_CHANGES = "⚠️ Нет изменений для сохранения"
MSG_EDIT_SAVED = f"{EMOJI_CHECKMARK} Изменения сохранены!"

# Добавление товара

MSG_ADD_ENTER_NAME = f"{EMOJI_EDIT} Введите название товара:"
MSG_ADD_ENTER_PRICE = f"{EMOJI_MONEY} Введите цену товара (число):"
MSG_ADD_ENTER_COUNTRY = "🌍 Введите страну производства (или /skip для пропуска):"
MSG_ADD_ENTER_SIZE = "📏 Введите размер/тип товара (или /skip для пропуска):"
MSG_ADD_ENTER_DESCRIPTION = f"{EMOJI_DESCRIPTION} Введите описание товара:"
MSG_ADD_ENTER_PHOTOS = f"{EMOJI_PHOTO} Отправьте фотографии товара (можно несколько).\nПо окончанию отправьте любой текст."
MSG_ADD_SELECT_CATEGORY = "Выберите категорию для товара:"

# Ввод данных
MSG_ENTER_NAME = f"{EMOJI_EDIT} Введите новое название товара:"
MSG_ENTER_PRICE = f"{EMOJI_MONEY} Введите новую цену (число):"
MSG_ENTER_COUNTRY = "🌍 Введите новую страну производства:"
MSG_ENTER_SIZE = "📏 Введите новый размер/тип:"
MSG_ENTER_DESCRIPTION = f"{EMOJI_DESCRIPTION} Введите новое описание:"
MSG_ENTER_PHOTOS = f"{EMOJI_PHOTO} Отправьте новые фотографии (можно несколько).\nКогда закончите, отправьте любой текст."

# Валидация
MSG_PRICE_INVALID = f"{EMOJI_CROSS} Цена должна быть числом. Попробуйте еще раз:"


def MSG_PHOTO_RECEIVED(count: int) -> str:
    return f"{EMOJI_CHECKMARK} Фото получено ({count}). Отправьте еще или любой текст для завершения."


MSG_PHOTO_READY = f"{EMOJI_CHECKMARK} Фотографии готовы к сохранению! Нажмите 'Сохранить изменения' в меню редактирования."
MSG_NO_PHOTOS = f"{EMOJI_CROSS} Фотографии не были загружены"


def MSG_FIELD_READY(field: str) -> str:
    return f"{EMOJI_CHECKMARK} {field} готово к сохранению! Нажмите 'Сохранить изменения' в меню редактирования."


# Поля
FIELD_NAME = "Название"
FIELD_PRICE = "Цена"
FIELD_COUNTRY = "Страна"
FIELD_SIZE = "Размер"
FIELD_DESCRIPTION = "Описание"


# ====== АДМИНИСТРАТОРЫ ======
EMOJI_ADMIN = "👥"
EMOJI_ADD_ADMIN = "➕"


# Кнопки админов
BTN_MANAGE_ADMINS = f"{EMOJI_ADMIN} Управление админами"
BTN_ADD_ADMIN = f"{EMOJI_ADD_ADMIN} Добавить админа"


# Сообщения админов
MSG_ADMINS_LIST = f"{EMOJI_ADMIN} Список администраторов:"
MSG_NO_ADMINS = "Нет администраторов"
MSG_ADMIN_ADDED = f"{EMOJI_CHECKMARK} Админ добавлен!"
MSG_ADMIN_REMOVED = f"{EMOJI_CHECKMARK} Админ удален!"
MSG_ADMIN_EXISTS = f"{EMOJI_CROSS} Этот пользователь уже является админом"

MSG_ENTER_ADMIN_NAME = f"{EMOJI_ADMIN} Введите имя нового администратора:"
MSG_ENTER_ADMIN_ID = f"{EMOJI_ADMIN} Введите Telegram ID пользователя для добавления в админы:"
MSG_INVALID_USER_ID = f"{EMOJI_CROSS} Неверный ID пользователя. Попробуйте еще раз:"
MSG_CANNOT_REMOVE_SELF = f"{EMOJI_CROSS} Нельзя удалить самого себя"


def MSG_ADMIN_INFO(username, user_id, date) -> str:
    return f"👤 {username or 'Нет имени'}\\nID: `{user_id}`\\nДобавлен: {date}"


# ====== ЗАЯВКИ ======
MSG_SELECT_LEADS_CATEGORY = f"{EMOJI_FOLDER} Выберите категорию для просмотра заявок:"
MSG_LEADS_NOT_FOUND = "Заявки не найдены"


def MSG_LEADS_IN_CATEGORY(name: str) -> str:
    return f"{EMOJI_PACKAGE} Заявки в категории {name}:"


# ====== НАСТРОЙКИ ======
MAX_PHOTOS_PER_PRODUCT = 10
PRODUCTS_PER_PAGE = 10
LEADS_PER_PAGE = 10

