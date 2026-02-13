from aiogram import Router

from .common import router as common_router
from .lead import router as lead_router
from .product_list import router as product_list_router
from .product_edit import router as product_edit_router
from .product_create import router as product_create_router
from .admin_management import router as admin_management_router
from middleware.admin_check import AdminCheckMiddleware


admin_router = Router()
admin_router.message.middleware(AdminCheckMiddleware())
admin_router.callback_query.middleware(AdminCheckMiddleware())

admin_router.include_router(common_router)
admin_router.include_router(lead_router)
admin_router.include_router(product_list_router)
admin_router.include_router(product_edit_router)
admin_router.include_router(product_create_router)
admin_router.include_router(admin_management_router)