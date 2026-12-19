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

# url = "https://www.avito.ru/groznyy/kommercheskaya_nedvizhimost/apartamenty_v_biznes-tsentre_tassam_rassrochka_8291511387?context=H4sIAAAAAAAA_wE6AMX_YToxOntzOjE6IngiO3M6MzY6IjI0YWUxY2Y0NDExZDM3YjEzZTNhNGM2MTIwOWY2NmI4YjhiNCI7fcQUIdo6AAAA"
# import asyncio

# import requests
# from bs4 import BeautifulSoup

# for i in range(30):
#     try:
#         response = requests.get(url, timeout=10)
#         print(f"Запрос {i + 1}: статус {response.status_code}")

       
#         soup = BeautifulSoup(response.text, "html.parser")

#         # Удаляем лишние теги, которые не несут текстового смысла
#         for tag in soup(["script", "style", "noscript", "header", "footer", "nav"]):
#             tag.decompose()

#         text = soup.get_text(separator=" ", strip=True)
#         # Выводим первые 500 символов текста (можно менять)
#         print("Текст страницы (первые 500 символов):", text[:500])
#         print("-" * 40)
        
#     except requests.RequestException as e:
#         print(f"Запрос {i + 1} не удался: {e}")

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