from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker, create_async_engine
from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession

from utils.config_env import ConfigEnv

config = ConfigEnv()

# Allow overriding via env; default to local SQLite for dev convenience
DATABASE_URL = config.database_url

engine: AsyncEngine = create_async_engine(
    DATABASE_URL,
    echo=config.sqlalchemy_echo,
    future=True,
)

async_session: async_sessionmaker[AsyncSession] = async_sessionmaker(
    engine, expire_on_commit=False, class_=AsyncSession
)


async def init_db() -> None:
    """Create database tables on startup."""
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """Yield an async SQLModel session for route dependencies."""
    async with async_session() as session:
        yield session

