from unittest import result

from fastapi import APIRouter
from ai.ai import *
import uvicorn
from schemas import *

from db import *
router = APIRouter()


from models import *
from patchright.async_api import async_playwright
from ai.ai_prompts import *
from services import *

import time


import asyncio


# from patchright.async_api import async_playwright
# import asyncio

# async def inspect_page(url: str, selector: str, endpoint_url: str):
#     async with async_playwright() as p:
#         browser = await p.chromium.connect_over_cdp(endpoint_url)
        
#         page = await browser.contexts[0].new_page()
#         await page.wait_for_timeout(2000)
#         try:
#             await page.goto(url)
#             elements = await page.locator(selector).all_inner_texts()
#             return elements
#         finally:
#             await page.close()



# # print(result)
# # async def extract_text(url: str, selector: str):
# #     async with async_playwright() as p:
# #         browser = await p.chromium.launch(headless=False)

# #         try:
# #             page = await browser.new_page()

# #             await page.goto(url, wait_until="domcontentloaded")

# #             element = page.locator(selector).first

# #             value = await element.inner_text()
# #             html = await element.inner_html()
# #             count = await page.locator(selector).count()

# #             print("TEXT:", repr(value))
# #             print("HTML:", html)
# #             print("COUNT:", count)

# #             return value

# #         finally:
# #             await browser.close()


# # result = asyncio.run(extract_text(
# #     "https://plati.market/itm/24-7-chat-gpt-6-1m-plus-pro-no-login-renewal-codex/4339392",
# #     ".product_price2"
# # ))

# # print("RESULT:", result)