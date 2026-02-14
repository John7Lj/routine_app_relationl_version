from sqlmodel import SQLModel
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from .config import settings as config

engine = create_async_engine(
    config.DB_URL,
    echo=True,
    future=True
)

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

session = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,  # ← This AsyncSession is from sqlalchemy.ext.asyncio
    expire_on_commit=False,
    autoflush=False
)

async def get_session():
    async with session() as sess:
        yield sess