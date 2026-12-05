import time
from models import *
import re
from schemas import *
from db import SessionDep
from ai.ai_prompts import *
from playwright.async_api import Browser, async_playwright
from ai.ai import ask_ai

from urllib.parse import urlparse

def detect_platform(url: str):
    host = urlparse(url).hostname or ""

    if host == "youtube.com" or host.endswith(".youtube.com") or host == "youtu.be":
        return "youtube"

    return "generic"

async def extract_data(g: Guide):
    result = []

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.goto(str(g.url), wait_until="domcontentloaded", timeout=30000)

        for item in g.selectors:
            
            field = next(
                field for field in g.entity.fields
                if field["key"] == item["key"]
            )
            data_type = field["data_type"]

            selector = item["selector"]
            print(repr(item))
            print(repr(selector), type(selector))
            element = page.locator(selector)

            await element.wait_for(
                state="attached",
                timeout=10000
            )
            count = await element.count()

            if item["method"] == "exists":
                value = count > 0

            elif count == 0:
                raise ValueError(f"Элемент не найден: {selector}")

            elif count > 1:
                raise ValueError(
                    f"Селектор {selector} нашёл {count} элементов. "
                    f"Нужно уточнить селектор."
                )

            if item["method"] == "text":
                value = await element.inner_text()

            elif item["method"] == "attribute":
                value = await element.get_attribute(item["attribute"])



            transform = item.get("transform")

            if transform:
                value = apply_transform(value, transform)

            
            if data_type == "float":
                found = re.search(r"\d+[.,]?\d*", str(value))
                if found:
                    clean_str = found.group().replace(",", ".")
                    value = float(clean_str)


            elif data_type == "int":
                found = re.search(r"\d+[.,]?\d*", str(value))
                if found:
                    clean_str = found.group().replace(",", ".")
                    value = int(clean_str)

            result.append({
                "key": item["key"],
                "value": value
            })

        await browser.close()
    return result


import base64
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
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(html, 'lxml')

    for tag in soup.find_all(trash_tags):
        tag.decompose()

    allowed_attrs = {"id", "class", "href"}
    for tag in soup.find_all(True):
        tag.attrs = {k: v for k, v in tag.attrs.items() if k in allowed_attrs}

    return str(soup)




async def build_entity_and_history_from_url(ques: Question, session: SessionDep, Browser: Browser):

    url = str(ques.url)

    context = await Browser.new_context()
    try:
        page = await context.new_page()
        await page.goto(url)
        html = await page.content()
    finally:
        await context.close()

    trash_tags = ["script", "style", "svg", "path", "noscript", "iframe", "video", "audio", "canvas", "link", "meta", "head", "footer",]
    html = clear_trash_tags(html, trash_tags)


    result = await ask_ai(create_entity_prompt(html, ques))


    entity = Entity(fields=result["fields"], user_id=4)
    guide = Guide(selectors=result["selectors"], entity=entity, url=str(ques.url), text_in_prompt=ques.text)
    session.add(entity)
    session.add(guide)
    await session.flush()

    data = await extract_data(guide)
    await session.commit()

    history = EntityData(entity_id=entity.id, fields=data)
    session.add(history)
    await session.commit()
    await session.refresh(entity)
    await session.refresh(guide)

    
    return entity, guide, history



async def build_entity_from_url(ques: Question, session: SessionDep, Browser: Browser, entity_to_update: Entity):

    url = str(ques.url)

    context = await Browser.new_context()
    try:
        page = await context.new_page()
        await page.goto(url)
        html = await page.content()
    finally:
        await context.close()

    trash_tags = ["script", "style", "svg", "path", "noscript", "iframe", "video", "audio", "canvas", "link", "meta", "head", "footer",]
    html = clear_trash_tags(html, trash_tags)


    result = await ask_ai(create_entity_prompt(html, ques))


    entity_to_update.fields = result["fields"]

    entity_to_update.guide.selectors = result["selectors"]
    entity_to_update.guide.url = str(ques.url)
    entity_to_update.guide.text_in_prompt = ques.text

    await session.commit()

    await session.refresh(entity_to_update)
    await session.refresh(entity_to_update.guide)

    return entity_to_update, entity_to_update.guide