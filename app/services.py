import time
from db.models import *
import re
from app.schemas import *
from db.db import SessionDep
from ai.ai_prompts import *
from patchright.async_api import Browser, async_playwright
from ai.ai import ask_ai
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from urllib.parse import urlparse
import httpx
import asyncio
from urllib.parse import urlparse
from fastapi import HTTPException
import base64
from bs4 import BeautifulSoup

def get_domain(url: str):
    return urlparse(url).netloc.removeprefix("www.")



async def extract_data(g: Guide, browser):
    result = []
    is_broken = False
    context = await browser.new_context(
    locale="en-US",
    timezone_id="Europe/Helsinki",
    geolocation={
        "latitude": 60.1699,
        "longitude": 24.9384
    },
    permissions=["geolocation"]
)

    try:
        page = await context.new_page()
        await page.goto(g.url, wait_until="commit", timeout=15000)
     
        
        await page.wait_for_timeout(3000)

        for item in g.selectors:
            if "youtube.com" in page.url:
                button = page.locator('button[aria-label="Принять все"]')

                if await button.count() > 0:
                    await button.first.click()
                
            selector = item["selector"]
           

            if not isinstance(selector, str) or not selector.strip():
                is_broken = True
                continue

            field = next(
                (field for field in g.entity.fields
                 if field["key"] == item["key"]),
                None
            )

            if field is None:
                is_broken = True
                continue

            data_type = field["data_type"]
            element = page.locator(selector)

            try:
                await element.first.wait_for(state="attached", timeout=10000)
            except Exception:
                is_broken = True
                continue

            count = await element.count()

            if count == 0:
                is_broken = True
                continue

            if item["method"] == "text":
                value = await element.first.inner_text()

            elif item["method"] == "attribute":
                value = await element.first.get_attribute(item["attribute"])

            elif item["method"] == "exists":
                value = True

            else:
                raise ValueError(f"Unknown method: {item['method']}")

            transform = item.get("transform")

            if transform:
                value = apply_transform(value, transform)

            if value is None:
                is_broken = True
                continue

            if data_type in ["float", "int", "integer"]:
                value = (
                    str(value)
                    .replace("\xa0", "")
                    .replace("\u202f", "")
                    .replace(" ", "")
                )

                if "," in value and "." in value:
                    if value.rfind(",") > value.rfind("."):
                        value = value.replace(".", "").replace(",", ".")
                    else:
                        value = value.replace(",", "")

                elif "," in value:
                    value = value.replace(",", ".")

                found = re.search(r"\d+(?:\.\d+)?", value)

                if not found:
                    is_broken = True
                    continue

                if data_type == "float":
                    value = float(found.group())
                else:
                    value = int(float(found.group()))

            elif data_type == "string":
                value = str(value).strip()

            value = value * field.get("multiplier", 1)
            result.append({
                "key": item["key"],
                "value": value
            })
    finally:
        await page.close()

    return result, is_broken






def apply_transform(value: str, transform: str):
    if transform == "base64_decode:rub":
        decoded = base64.b64decode(value).decode("utf-8")

        for part in decoded.split("|"):
            currency, amount = part.split(":")

            if currency == "rub":
                return float(amount)

    if transform == "parse_float":
        return float(value)

    return value







def clear_trash_tags(html, trash_tags):
    

    soup = BeautifulSoup(html, 'lxml')

    for tag in soup.find_all(trash_tags):
        tag.decompose()

    allowed_attrs = {"id", "class", "href"}
    for tag in soup.find_all(True):
        tag.attrs = {k: v for k, v in tag.attrs.items() if k in allowed_attrs}

    return str(soup)









async def update_entity_from_url(ques: Question, session: SessionDep, browser: Browser, entity_to_update: Entity, cangetnull: bool):
    url = str(ques.url)

    context = browser.contexts[0]

    try:
        page = await context.new_page()
        try:
            await page.goto(url, wait_until="commit", timeout=30000)
        except Exception as e:
            print(f"Не удалось открыть {url}: {e}")
            return None, False 
        await page.wait_for_timeout(6000)
        html = await page.content()
    finally:
        await page.close()

    trash_tags = ["script", "style", "svg", "path", "noscript", "iframe", "video", "audio", "canvas", "link", "footer",]
    html = clear_trash_tags(html, trash_tags)

    print("now_ai_works")
    result = await ask_ai(create_entity_prompt(html, ques))
    print("ai_finaled")

    wanna_change = result["think_wanna_change"]
    entity_to_update.fields = result["fields"]

    if cangetnull is False:
            if not result or not result.get("selectors"):
                raise HTTPException(422, "AI не смог создать селекторы")
       
    entity_to_update.guide.selectors = result["selectors"]
    entity_to_update.guide.url = str(ques.url)
    entity_to_update.guide.text_in_prompt = ques.text

    await session.commit()

    await session.refresh(entity_to_update)
    await session.refresh(entity_to_update.guide)

    return entity_to_update, wanna_change







async def extract_all(entities, browser, limit=5):
    sem = asyncio.Semaphore(limit)         

    async def one(item):
        async with sem:
            try:
                return await extract_data(item.guide, browser)
            except Exception as e:
                print(f"Ошибка entity {item.id}: {e}")
                return [], True             #

    return await asyncio.gather(*(one(item) for item in entities))


def has_techerror(guide):
    selectors = guide.selectors or []

    if isinstance(selectors, dict):
        selectors = [
            {"key": key, **value}
            for key, value in selectors.items()
            if isinstance(value, dict)
        ]

    return any(s.get("method") == "techerror" for s in selectors)


