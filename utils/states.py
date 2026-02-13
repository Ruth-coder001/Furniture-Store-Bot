from aiogram.fsm.state import State, StatesGroup

class AddProduct(StatesGroup):
    """Состояния для админ-панели при добавлении нового товара."""
    name = State()
    category = State()
    price = State()
    country = State()
    product_type = State()
    photos = State()
    description = State()


class EditProduct(StatesGroup):
    """Состояния для редактирования товара."""
    field = State()
    new_value = State()


class ContactStates(StatesGroup):
    """Состояния для клиента при запросе консультации или вопросе."""
    waiting_for_name = State()
    waiting_for_phone = State()
    waiting_for_comment = State()


class AddAdmin(StatesGroup):
    """Состояния для добавления нового админа."""
    waiting_for_name = State()
    waiting_for_user_id = State()
