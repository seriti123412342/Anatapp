from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from fastapi import Depends
from config import settings
from typing import Annotated

async_engine = create_async_engine(
    settings.DATABASE_URL_asyncpg, 
    echo=True, pool_size=5,
    max_overflow=10,
    pool_pre_ping=True)

new_session = async_sessionmaker(async_engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass

async def get_session():
    async with new_session() as session:
        yield session


SessionDep = Annotated[AsyncSession, Depends(get_session)]


from fastapi import Depends, Request
from playwright.async_api import Browser

def get_browser(request: Request) -> Browser:
    return request.app.state.browser

BrowserDep = Annotated[Browser, Depends(get_browser)]

async def setup_database():
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    return {'ok': True, 'message': 'Database setup completed successfully'}