import asyncio
import sys
from contextlib import asynccontextmanager


from fastapi import FastAPI

if sys.platform == "win32":
    asyncio.set_event_loop_policy(
        asyncio.WindowsProactorEventLoopPolicy()
    )

from db.db import setup_database, close_database
from routers import entities, histories


@asynccontextmanager
async def lifespan(app: FastAPI):
    await setup_database()

    try:
        yield
    finally:
        await close_database()


app = FastAPI(
    title="Anatapp",
    description="Universal AI-powered Data Monitoring Platform",
    version="1.0.0",
    lifespan=lifespan,
)


app.include_router(entities.router)
app.include_router(histories.router)