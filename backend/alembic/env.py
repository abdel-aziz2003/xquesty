"""
alembic/env.py
==============
Tells Alembic HOW to connect and WHAT schema to compare against.

Key points for XQuesty:
  * The database URL comes from settings.DIRECT_URL (session pooler, port 5432)
    — migrations (DDL) must NOT go through the transaction pooler (6543).
  * target_metadata = Base.metadata, and we import app.models so every model
    is registered on that metadata for --autogenerate to see.
"""

from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.core.config import settings
from app.core.database import Base
import app.models  # noqa: F401  -- registers all models on Base.metadata

# Alembic Config object (reads alembic.ini).
config = context.config

# Inject our migration URL (DIRECT_URL) instead of the blank ini value.
config.set_main_option("sqlalchemy.url", settings.DIRECT_URL)

# Set up logging from the ini file.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# The metadata Alembic compares the DB against to detect changes.
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Generate SQL without a live DB connection (`alembic upgrade --sql`)."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations against the live database (the normal path)."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
