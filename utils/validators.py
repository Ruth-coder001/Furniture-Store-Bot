"""
Модуль валидации данных
"""


def validate_price(text: str) -> tuple[bool, float | None]:
    """ Проверяет корректность введенной цены """
    if not text or not isinstance(text, str):
        return False, None

    if not text.replace('.', '', 1).isdigit():
        return False, None
    
    try:
        price = float(text)
        if price < 0:
            return False, None
        return True, price
    except (ValueError, TypeError):
        return False, None
