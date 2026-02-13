"""
CRUD операции для категорий с использованием базового класса
"""
from sqlalchemy import select
from database.models import Category
from database.engine import async_session
from crud.base import BaseCRUD
from utils.logger import log_error


class CategoryCRUD(BaseCRUD[Category]):
    """CRUD для категорий"""
    def __init__(self):
        super().__init__(Category)
    
    async def seed_categories(self):
        """Создание основных категорий"""
        target_categories = [
            "Спальная мебель", "Кухонная мебель", "Мягкая мебель",
            "Столы и стулья", "Тумбы и комоды", "Матрасы", "Шкафы"
        ]
        try:
            async with async_session() as session:
                async with session.begin():
                    for name in target_categories:
                        stmt = select(Category).where(Category.name == name)
                        res = await session.execute(stmt)
                        if not res.scalar_one_or_none():
                            session.add(Category(name=name))
        except Exception as e:
            log_error(e, "Error seeding categories")
    
    async def seed_subcategories(self):
        """Создание подкатегорий"""
        structure = {
            "Спальная мебель": ["Российская", "Турецкая", "Кровати"],
            "Кухонная мебель": ["Прямая", "Угловая"],
            "Мягкая мебель": ["Российская", "Турецкая"]
        }
        try:
            async with async_session() as session:
                async with session.begin():
                    for parent_name, subcats in structure.items():
                        stmt = select(Category).where(
                            Category.name == parent_name,
                            Category.parent_id.is_(None)
                        )
                        parent = (await session.execute(stmt)).scalar_one_or_none()
                        if parent:
                            for subcat_name in subcats:
                                stmt = select(Category).where(
                                    Category.name == subcat_name,
                                    Category.parent_id == parent.id
                                )
                                if not (await session.execute(stmt)).scalar_one_or_none():
                                    session.add(Category(name=subcat_name, parent_id=parent.id))
        except Exception as e:
            log_error(e, "Error seeding subcategories")
    
    async def get_all_categories(self) -> list[Category]:
        """Получает все категории"""
        return await self.get_all()
    
    async def get_category_by_name(self, name: str) -> Category | None:
        """Получает категорию по названию"""
        try:
            async with async_session() as session:
                stmt = select(Category).where(Category.name == name)
                result = await session.execute(stmt)
                return result.scalar_one_or_none()
        except Exception as e:
            log_error(e, f"Error getting category by name {name}")
            return None
    
    async def get_parent_categories(self) -> list[Category]:
        """Получает все родительские категории"""
        try:
            async with async_session() as session:
                stmt = select(Category).where(Category.parent_id.is_(None))
                result = await session.execute(stmt)
                return list(result.scalars().all())
        except Exception as e:
            log_error(e, "Error getting parent categories")
            return []
    
    async def get_subcategories(self, parent_id: int) -> list[Category]:
        """Получает все подкатегории для указанной категории"""
        try:
            async with async_session() as session:
                stmt = select(Category).where(Category.parent_id == parent_id)
                result = await session.execute(stmt)
                return list(result.scalars().all())
        except Exception as e:
            log_error(e, f"Error getting subcategories for parent {parent_id}")
            return []
    
    async def get_category_by_id(self, category_id: int) -> Category | None:
        """Получает категорию по ID"""
        return await self.get_by_id(category_id)


category_crud = CategoryCRUD()