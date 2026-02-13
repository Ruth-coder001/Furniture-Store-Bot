
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from config import DATABASE_URL
from database.models import Base

engine = create_async_engine(DATABASE_URL, echo=False)

async_session = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

async def drop_db():
    """Удаление всех таблиц (используется при сбросе данных)."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

async def get_session() -> AsyncSession:
    """Генератор сессий для использования в зависимостях или обработчиках."""
    async with async_session() as session:
        yield session