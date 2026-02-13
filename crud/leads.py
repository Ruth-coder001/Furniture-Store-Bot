"""
CRUD операции для лидов
"""
from sqlalchemy.orm import selectinload
from sqlalchemy import select, func
from database.models import Lead, Product
from database.engine import async_session

async def create_lead(data: dict) -> Lead:
    """Создание заявки"""
    async with async_session() as session:
        new_lead = Lead(**data)
        session.add(new_lead)
        await session.commit()
        await session.refresh(new_lead)
        return new_lead

async def get_all_leads() -> list[Lead]:
    """Получение всех заявки"""
    async with async_session() as session:
       stmt = select(Lead).order_by(Lead.id.desc())
       return (await session.execute(stmt)).scalars().all()


async def get_lead_by_id(lead_id: int) -> Lead | None:
    """Получить одну заявку по ID"""
    async with async_session() as session:
        return await session.get(Lead, lead_id)


async def update_lead_status(lead_id: int, new_status: str) -> bool:
    """Обновление статус заявки"""
    async with async_session() as session:
        async with session.begin():
            lead = await session.get(Lead, lead_id)
            if lead:
                lead.status = new_status
                return True
            return False

async def get_all_leads_with_products() -> list[Lead]:
    """Загружаем лиды вместе со связанными объектами Product"""
    async with async_session() as session:
        stmt = select(Lead).options(selectinload(Lead.product)).order_by(Lead.id.desc())
        result = await session.execute(stmt)
        return result.scalars().all()


async def get_active_leads() -> list[Lead]:
    """Фильтруем: берем только те, что НЕ завершены ('completed') и НЕ отменены ('cancelled')"""
    async with async_session() as session:
        stmt = (
            select(Lead)
            .options(selectinload(Lead.product))
            .where(Lead.status.in_(['Новая', 'в работе']))  # Показываем новые и принятые в работу
            .order_by(Lead.id.desc())
        )
        result = await session.execute(stmt)
        return result.scalars().all()


async def get_leads_by_category(category_id: int) -> list[Lead]:
    """Получить все заявки по категории"""
    async with async_session() as session:
        stmt = (
            select(Lead)
            .options(selectinload(Lead.product))
            .where(Lead.category_id == category_id)
            .order_by(Lead.id.desc())
        )
        result = await session.execute(stmt)
        return result.scalars().all()


async def get_active_leads_by_category(category_id: int) -> list[Lead]:
    """Получить активные заявки по категории"""
    async with async_session() as session:
        stmt = (
            select(Lead)
            .options(selectinload(Lead.product))
            .where(
                Lead.category_id == category_id,
                Lead.status.in_(['Новая', 'в работе'])
            )
            .order_by(Lead.id.desc())
        )
        result = await session.execute(stmt)
        return result.scalars().all()


async def get_active_leads_by_product(product_id: int) -> list[Lead]:
    """Получить активные заявки по конкретному товару"""
    async with async_session() as session:
        stmt = (
            select(Lead)
            .options(selectinload(Lead.product))
            .where(
                Lead.product_id == product_id,
                Lead.status.in_(['Новая', 'в работе'])
            )
            .order_by(Lead.id.desc())
        )
        result = await session.execute(stmt)
        return result.scalars().all()


async def get_completed_leads_by_category(category_id: int) -> list[Lead]:
    """Получить завершенные заявки по категории"""
    async with async_session() as session:
        stmt = (
            select(Lead)
            .options(selectinload(Lead.product))
            .where(
                Lead.category_id == category_id,
                Lead.status == 'завершен'
            )
            .order_by(Lead.id.desc())
        )
        result = await session.execute(stmt)
        return result.scalars().all()


async def get_completed_leads_by_product(product_id: int) -> list[Lead]:
    """Получить завершенные заявки по конкретному товару"""
    async with async_session() as session:
        stmt = (
            select(Lead)
            .options(selectinload(Lead.product))
            .where(
                Lead.product_id == product_id,
                Lead.status == 'завершен'
            )
            .order_by(Lead.id.desc())
        )
        result = await session.execute(stmt)
        return result.scalars().all()


async def get_products_with_active_leads_in_category(category_id: int):
    """Получить список товаров из категории, по которым есть активные заявки"""
    async with async_session() as session:
        
        stmt = (
            select(
                Product.id,
                Product.name,
                func.count(Lead.id).label('leads_count')
            )
            .join(Lead, Lead.product_id == Product.id)
            .where(
                Product.category_id == category_id,
                Lead.status.in_(['Новая', 'в работе'])
            )
            .group_by(Product.id, Product.name)
            .order_by(func.count(Lead.id).desc())
        )
        
        result = await session.execute(stmt)
        return result.all()


async def get_products_with_completed_leads_in_category(category_id: int):
    """Получить список товаров из категории, по которым есть завершенные заявки"""
    async with async_session() as session:
        
        stmt = (
            select(
                Product.id,
                Product.name,
                func.count(Lead.id).label('leads_count')
            )
            .join(Lead, Lead.product_id == Product.id)
            .where(
                Product.category_id == category_id,
                Lead.status == 'завершен'
            )
            .group_by(Product.id, Product.name)
            .order_by(func.count(Lead.id).desc())
        )
        
        result = await session.execute(stmt)
        return result.all()
