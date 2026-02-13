import asyncio
from logging.config import fileConfig
from sqlalchemy import pool
from sqlalchemy.ext.asyncio import async_engine_from_config
from alembic import context

# Импортируем твой DATABASE_URL и метаданные моделей
from config import DATABASE_URL
from database.models import Base  # Убедись, что путь верный

# Это объект конфигурации Alembic
config = context.config

# Устанавливаем URL из твоего config.py
config.set_main_option("sqlalchemy.url", DATABASE_URL)

# Интерпретируем конфиг-файл для логирования
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata

def do_run_migrations(connection):
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()

async def run_migrations_online():
    """Запуск миграций в асинхронном режиме."""
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()

if context.is_offline_mode():
    # Для генерации SQL-скриптов (редко нужно)
    context.configure(
        url=DATABASE_URL,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()
else:
    # Запуск асинхронно
    asyncio.run(run_migrations_online())