import time
from models import *
import re
from schemas import *
from db import SessionDep
from ai.ai_prompts import *
from playwright.async_api import Browser, async_playwright
from ai.ai import ask_ai
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from urllib.parse import urlparse

def detect_platform(url: str):
    host = urlparse(url).hostname or ""

    if host == "youtube.com" or host.endswith(".youtube.com") or host == "youtu.be":
        return "youtube"

    return "generic"

async def extract_data(g: Guide, browser: Browser):
    result = []
    is_broken = False
    context = await browser.new_context()

    try:
        page = await context.new_page()
        await page.goto(g.url, wait_until="domcontentloaded", timeout=15000)

        for item in g.selectors:
            selector = item["selector"]

            if not isinstance(selector, str) or not selector.strip():
                continue

            field = next(
                field for field in g.entity.fields                
                if field["key"] == item["key"]
            )

            data_type = field["data_type"]
            
            element = page.locator(selector)
            count = await element.count()

            if item["method"] == "exists":
                value = count > 0
            elif count != 1:
                is_broken = True
                continue
            elif item["method"] == "text":
                value = await element.inner_text()
            elif item["method"] == "attribute":
                value = await element.get_attribute(item["attribute"])
            else:
                raise ValueError(f"Неизвестный метод: {item['method']}")
            
            transform = item.get("transform")

            if transform:
                value = apply_transform(value, transform)

            
            if data_type == "float":
                found = re.search(r"\d+[.,]?\d*", str(value))
                if found:
                    clean_str = found.group().replace(",", ".")
                    value = float(clean_str)


            elif data_type in ["int", "integer"]:
                found = re.search(r"\d+[.,]?\d*", str(value))
                if found:
                    clean_str = found.group().replace(",", ".")
                    value = int(clean_str)

            result.append({
                "key": item["key"],
                "value": value 
            })
            
    finally:
            await context.close()
        
    return result, is_broken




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






async def build_entity_and_history_from_url(ques: Question, session: SessionDep, browser: Browser):

    url = str(ques.url)

    context = await browser.new_context()
    try:
        page = await context.new_page()
        await page.goto(url, wait_until="domcontentloaded", timeout=15000)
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

    data, is_broken = await extract_data(guide, browser)
    await session.commit()

    history = EntityData(entity_id=entity.id, fields=data)
    session.add(history)
    await session.commit()
    await session.refresh(entity)
    await session.refresh(guide)

    
    return entity, guide, history





async def update_entity_from_url(ques: Question, session: SessionDep, browser: Browser, entity_to_update: Entity):

    url = str(ques.url)

    context = await browser.new_context()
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











async def update_histories(session: SessionDep, user: IntegerFieldSchema, browser: Browser):
    e_d = await session.execute(
    select(Entity)
    .options(selectinload(Entity.guide))
    .where(Entity.user_id == user.data)
)
    entities = e_d.scalars().all()


    histories = []
    preveious_exists = 0
    result = []


        
    for item in entities:
        guide = item.guide

        previous = await session.scalar(
        select(EntityData)
        .where(EntityData.entity_id == item.id)
        .order_by(EntityData.created_at.desc())
        .limit(1)
        )

        differences = 0
 
        data, is_broken = await extract_data(guide, browser)
        

        for field in item.fields:
            value = next((x["value"] for x in data if x["key"] == field["key"]), None)
            if value is None:
                continue   
            data_type = field["data_type"]
            if data_type == "int" and type(value) is not int:
                is_broken = True
            elif data_type == "float" and not isinstance(value, (int, float)):
                is_broken = True
            elif data_type == "string" and not isinstance(value, str):
                is_broken = True
            if is_broken:
                break

        if is_broken:
            
            broken_selectors = [
                s for s in item.guide.selectors
                if s.get("selector") is not None
            ]

            if not broken_selectors:
                continue
            ques = Question(
                text=item.guide.text_in_prompt,
                url=item.guide.url
                )
            new_item, new_guide = await update_entity_from_url(ques=ques, session=session, browser=browser, entity_to_update=item)
            guide = new_guide
            item = new_item
            data, is_broken = await extract_data(guide, browser)


        history = EntityData(entity_id=item.id, fields=data)

        histories.append(history)

        if previous:
            preveious_exists += 1
            for field in item.fields:
                key = field["key"]

                if field["data_type"] in ["float", "int", "integer"]:
                    
                    new_value = next((x["value"] for x in data if x["key"] == key), None)
                    old_value = next((x["value"] for x in previous.fields if x["key"] == key), None)
                    
                    if new_value is None or old_value is None:
                        continue
                    
                    if data_type == "float":
                        new_value = float(new_value)
                        old_value = float(old_value)
                    else:
                        new_value = int(new_value)
                        old_value = int(old_value)
                    
                    differences = new_value - old_value
                    
                    result.append({
                            "entity_id": item.id,
                            "key": field["key"],
                            "differences": differences,
                            "final": f"Ваши данные изменились на {differences} за последнее обновление"
                            })
                
                elif field["data_type"] in ["string", "str"]:
                    old_value = next((x["value"] for x in previous.fields if x["key"] == key), None)
                    new_value = next((x["value"] for x in data if x["key"] == key), None)
                    
                    if new_value is None or old_value is None:
                        
                        continue

                    differences = new_value
                    if old_value == new_value:
                        result.append({
                            "entity_id": item.id,
                            "key": field["key"],
                            "differences": differences,
                            "final": f"Ваши данные {differences} Не изменились за последнее обновление "
                            })
                    else:
                        result.append({
                                "entity_id": item.id,
                                "key": field["key"],
                                "differences": differences,
                                "final": f"Ваши данные из:{old_value} стали:{differences} за последнее обновление"
                                })
                        

    return result, histories, preveious_exists




