from fastapi import FastAPI, HTTPException, Response, Depends
import test
import asyncio
from authx import AuthX, AuthXConfig
import sys
if sys.platform == "win32":
    asyncio.set_event_loop_policy(
        asyncio.WindowsProactorEventLoopPolicy()
    )


import uvicorn
import endpoints
from db import setup_database
from contextlib import asynccontextmanager
from patchright.async_api import async_playwright

from seleniumbase import sb_cdp


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield




app = FastAPI(lifespan=lifespan)



app.include_router(endpoints.router)
app.include_router(test.router)



if __name__ == '__main__':
    uvicorn.run("main:app", reload=True)







