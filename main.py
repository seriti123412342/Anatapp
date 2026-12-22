from fastapi import FastAPI
import asyncio
import sys
import uvicorn
import endpoints
from db import setup_database
from contextlib import asynccontextmanager

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())


@asynccontextmanager
async def lifespan(app: FastAPI):
    await setup_database()
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(endpoints.router)


if __name__ == "__main__":
    uvicorn.run("main:app", reload=True)
