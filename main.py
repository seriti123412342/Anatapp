from fastapi import FastAPI, HTTPException, Response, Depends
import test
import asyncio

import sys

if sys.platform == "win32":
    asyncio.set_event_loop(asyncio.ProactorEventLoop())

import uvicorn
import endpoints
from db import setup_database
from contextlib import asynccontextmanager
from playwright.async_api import async_playwright

@asynccontextmanager
async def lifespan(app: FastAPI):
    await setup_database()

    playwright = await async_playwright().start()
    app.state.browser = await playwright.chromium.launch()

    yield

    await app.state.browser.close()
    await playwright.stop()

app = FastAPI(lifespan=lifespan)
app.include_router(endpoints.router)
app.include_router(test.router)



if __name__ == '__main__':
    uvicorn.run("main:app", reload=True)







