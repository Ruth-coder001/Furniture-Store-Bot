import logging
import sys


def setup_logger(name: str = "bot", level: int = logging.INFO) -> logging.Logger:
    """Настройка логгера с выводом в консоль """
    logger = logging.getLogger(name)
    logger.setLevel(level)

    if logger.handlers:
        return logger
    
    # Формат сообщений
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    return logger

logger = setup_logger()


def log_error(error: Exception, context: str = "") -> None:
    logger.error(f"{context}: {type(error).__name__}: {str(error)}", exc_info=True)


def log_user_action(user_id: int, action: str, details: str = "") -> None:
    logger.info(f"User {user_id} - {action} {details}".strip())