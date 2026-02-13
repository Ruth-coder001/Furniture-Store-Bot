"""
Базовый CRUD класс для всех моделей
"""
from sqlalchemy import select
from database.engine import async_session
from utils.logger import log_error


class BaseCRUD[T]:
    """Базовый класс для CRUD операций"""
    def __init__(self, model: type[T]):
        self.model = model
    
    async def get_by_id(self, item_id: int) -> T | None:
        """Получает объект по ID"""
        try:
            async with async_session() as session:
                result = await session.get(self.model, item_id)
                return result
        except Exception as e:
            log_error(e, f"Error getting {self.model.__name__} by id {item_id}")
            return None
    
    async def get_all(self, limit: int | None = None) -> list[T]:
        """Получает все объекты"""
        try:
            async with async_session() as session:
                query = select(self.model)
                if limit:
                    query = query.limit(limit)
                
                result = await session.execute(query)
                return list(result.scalars().all())
        except Exception as e:
            log_error(e, f"Error getting all {self.model.__name__}")
            return []
    
    async def create(self, **kwargs) -> T | None:
        """Создает новый объект"""
        try:
            async with async_session() as session:
                async with session.begin():
                    obj = self.model(**kwargs)
                    session.add(obj)
                    await session.flush()
                    await session.refresh(obj)
                    return obj
        except Exception as e:
            log_error(e, f"Error creating {self.model.__name__}")
            return None
    
    async def update(self, item_id: int, data: dict) -> bool:
        """Обновляет объект"""
        try:
            async with async_session() as session:
                async with session.begin():
                    obj = await session.get(self.model, item_id)
                    if obj:
                        for key, value in data.items():
                            if hasattr(obj, key) and value is not None:
                                setattr(obj, key, value)
                        return True
                    return False
        except Exception as e:
            log_error(e, f"Error updating {self.model.__name__} {item_id}")
            return False
    
    async def delete(self, item_id: int) -> bool:
        """Удаляет объект"""
        try:
            async with async_session() as session:
                async with session.begin():
                    obj = await session.get(self.model, item_id)
                    if obj:
                        await session.delete(obj)
                        return True
                    return False
        except Exception as e:
            log_error(e, f"Error deleting {self.model.__name__} {item_id}")
            return False
