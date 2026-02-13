import asyncio
from aiogram import Bot, Dispatcher
from config import TOKEN, ADMIN_ID

from handlers.user import user_router
from handlers.admin import admin_router
from crud import seed_categories, seed_subcategories, init_super_admin
from utils.logger import logger

bot = None


async def main():
    global bot
    bot = Bot(token=TOKEN)
    dp = Dispatcher()
    dp.include_router(admin_router)
    dp.include_router(user_router)

    await seed_categories()
    await seed_subcategories()

    await init_super_admin(ADMIN_ID)
    logger.info(f"Супер-админ инициализирован: {ADMIN_ID}")

    await bot.delete_webhook(drop_pending_updates=True)

    logger.info("Бот запущен и готов к работе")
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Бот выключен")
