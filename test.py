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


from patchright.async_api import async_playwright
import asyncio

# async def inspect_page(url: str, selector: str):
#     async with async_playwright() as p:
#         browser = await p.chromium.connect_over_cdp(endpoint_url)

#         try:
#             page = await browser.contexts[0].new_page()

#             await page.goto(
#                 url,
#                 wait_until="domcontentloaded",
#                 timeout=30000
#             )

#             await page.wait_for_selector(selector, timeout=15000)

#             elements = page.locator(selector)
#             count = await elements.count()

#             results = []

#             for i in range(count):
#                 element = elements.nth(i)

#                 results.append({
#                     "index": i,
#                     "text": await element.inner_text(),
#                     "html": await element.evaluate(
#                         "(el) => el.outerHTML"
#                     ),
#                     "visible": await element.is_visible()
#                 })

#             return results

#         finally:
#             await page.close()

# result = asyncio.run(inspect_page(
#     "https://plati.market/itm/auto-steam-turkey-usa-gift-key-code-kod-popoln-tl-tr-usd/3651125",
#     "#seller_info_popup_template .id_seller_info_popup .body-semibold"
# ))

# # print(result)

# print(result)
# async def extract_text(url: str, selector: str):
#     async with async_playwright() as p:
#         browser = await p.chromium.launch(headless=False)

#         try:
#             page = await browser.new_page()

#             await page.goto(url, wait_until="domcontentloaded")

#             element = page.locator(selector).first

#             value = await element.inner_text()
#             html = await element.inner_html()
#             count = await page.locator(selector).count()

#             print("TEXT:", repr(value))
#             print("HTML:", html)
#             print("COUNT:", count)

#             return value

#         finally:
#             await browser.close()


# result = asyncio.run(extract_text(
#     "https://plati.market/itm/24-7-chat-gpt-6-1m-plus-pro-no-login-renewal-codex/4339392",
#     ".product_price2"
# ))

# print("RESULT:", result)