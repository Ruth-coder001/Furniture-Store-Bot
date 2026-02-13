from .categories import category_crud
from .products import product_crud

seed_categories = category_crud.seed_categories
get_all_categories = category_crud.get_all_categories
get_category_by_name = category_crud.get_category_by_name
get_parent_categories = category_crud.get_parent_categories
get_subcategories = category_crud.get_subcategories
get_category_by_id = category_crud.get_category_by_id
seed_subcategories = category_crud.seed_subcategories

add_product = product_crud.add_product
get_all_products = product_crud.get_all_products
get_products_by_category_id = product_crud.get_products_by_category_id
get_product_by_id = product_crud.get_product_by_id
update_product = product_crud.update_product
delete_product = product_crud.delete_product

from .leads import (
    create_lead,
    get_all_leads,
    get_lead_by_id,
    update_lead_status,
    get_all_leads_with_products,
    get_active_leads,
    get_leads_by_category,
    get_active_leads_by_category,
    get_active_leads_by_product,
    get_products_with_active_leads_in_category,
    get_completed_leads_by_category,
    get_completed_leads_by_product,
    get_products_with_completed_leads_in_category
)
from .admins import (
    is_admin,
    get_all_admins,
    add_admin,
    remove_admin,
    init_super_admin
)

