from aiogram import Router
from .menu import router as menu_router
from .catalog import router as catalog_router
from .orders import router as orders_router

user_router = Router()

user_router.include_routers(
    menu_router,
    catalog_router,
    orders_router
)