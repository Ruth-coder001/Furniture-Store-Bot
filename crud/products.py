"""
CRUD операции для products с использованием базового класса
"""

from sqlalchemy import select
from database.models import Product
from database.engine import async_session
from crud.base import BaseCRUD
from utils.logger import log_error


class ProductCRUD(BaseCRUD[Product]):
    def __init__(self):
        super().__init__(Product)
    
    async def add_product(self, data: dict) -> Product | None:
        try:
            async with async_session() as session:
                async with session.begin():
                    new_product = Product(
                        name=data['name'],
                        description=data.get('description', ''),
                        price=float(data.get('price', 0)),
                        country=data.get('country', ''),
                        size=data.get('size', ''),
                        product_type=data.get('product_type'),
                        images=','.join(data.get('photos', [])),
                        category_id=int(data['category_id'])
                    )
                    session.add(new_product)
                    await session.flush()
                    return new_product
        except Exception as e:
            log_error(e, "Error adding product")
            return None
    
    async def get_all_products(self) -> list[Product]:
        return await self.get_all()
    
    async def get_products_by_category_id(self, category_id: int) -> list[Product]:
        try:
            async with async_session() as session:
                stmt = select(Product).where(Product.category_id == category_id)
                result = await session.execute(stmt)
                return list(result.scalars().all())
        except Exception as e:
            log_error(e, f"Error getting products by category_id {category_id}")
            return []
    
    async def get_product_by_id(self, product_id: int) -> Product | None:
        return await self.get_by_id(product_id)
    
    async def update_product(self, product_id: int, data: dict) -> bool:
        return await self.update(product_id, data)
    
    async def delete_product(self, product_id: int) -> bool:
        return await self.delete(product_id)


product_crud = ProductCRUD()