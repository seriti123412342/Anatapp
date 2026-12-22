from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession,
)

from config import settings
from db.models import Base


async_engine = create_async_engine(
    settings.database_url,
    pool_size=5,
    max_overflow=10,
    pool_pre_ping=True,
)

new_session = async_sessionmaker(
    async_engine,
    expire_on_commit=False,
)


async def get_session():
    async with new_session() as session:
        yield session


SessionDep = Annotated[
    AsyncSession,
    Depends(get_session),
]


async def setup_database():
    async with async_engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)


async def close_database():
    await async_engine.dispose()

from fastapi import Request
from playwright.async_api import Browser


def get_browser(request: Request) -> Browser:
    return request.app.state.browser


BrowserDep = Annotated[Browser, Depends(get_browser)]