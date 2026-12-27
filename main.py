import asyncio
import sys
from contextlib import asynccontextmanager
from browser import *

from fastapi import FastAPI

if sys.platform == "win32":
    asyncio.set_event_loop_policy(
        asyncio.WindowsProactorEventLoopPolicy()
    )

from db.db import close_database
from routers import entities, histories


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.browser, app.state.endpoint_url = await create_browser()
    yield
    app.state.browser.stop()



app = FastAPI(
    title="Anatapp",
    description="Universal AI-powered Data Monitoring Platform",
    version="1.0.0",
    lifespan=lifespan,
)


app.include_router(entities.router)
app.include_router(histories.router)