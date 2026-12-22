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
    context = browser.contexts[0]

    try:
        page = await context.new_page()
        await page.goto(g.url, wait_until="domcontentloaded", timeout=15000)
     
        
        await page.wait_for_timeout(2000)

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






async def build_entity_and_history_from_url(ques: Question, session: SessionDep, page, browser):
    url = str(ques.url)
    
    await page.goto(url, wait_until="domcontentloaded", timeout=30000)

    await page.wait_for_timeout(3000)

    html = await page.locator("body").inner_html()


    trash_tags = [
        "script", "style", "svg", "path", "noscript",
        "iframe", "video", "audio", "canvas",
        "link", "footer"
    ]

    html = clear_trash_tags(html, trash_tags)

    print("now_ai_works")
    result = await ask_ai(create_entity_prompt(html, ques))
    print("ai_finaled")
    
    entity = Entity(fields=result["fields"], title=ques.title)
    guide = Guide(selectors=result["selectors"], entity=entity, url=url, text_in_prompt=ques.text)

    session.add(entity)
    session.add(guide)
    await session.flush()

    data, is_broken = await extract_data(guide, browser)
    history = EntityData(entity_id=entity.id, fields=data)

    session.add(history)
    await session.commit()
    await session.refresh(entity)
    await session.refresh(guide)
    
    return entity, guide, history


async def update_entity_from_url(ques: Question, session: SessionDep, browser: Browser, entity_to_update: Entity, cangetnull: bool):
    url = str(ques.url)

    context = browser.contexts[0]

    try:
        page = await context.new_page()
        await page.goto(url, wait_until="domcontentloaded", timeout=30000)


        
        await page.wait_for_timeout(6000)
        html = await page.content()
    finally:
        await page.close()

    trash_tags = ["script", "style", "svg", "path", "noscript", "iframe", "video", "audio", "canvas", "link", "footer",]
    html = clear_trash_tags(html, trash_tags)

    print("now_ai_works")
    result = await ask_ai(create_entity_prompt(html, ques))
    print("ai_finaled")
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

    return entity_to_update







async def extract_all(entities, browser, limit=5):
    sem = asyncio.Semaphore(limit)          # не больше 5 вкладок одновременно

    async def one(item):
        async with sem:
            try:
                return await extract_data(item.guide, browser)
            except Exception as e:
                print(f"Ошибка entity {item.id}: {e}")
                return [], True             # как «сломанный» Guide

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




async def update_histories(session: SessionDep, page, browser ):
    e_d = await session.scalars(
        select(Entity)
        .options(selectinload(Entity.guide))
        .order_by(Entity.id.asc())
    )

    entities = e_d.all()

    #LISTS AND ПЕРЕМЕННЫЕ
    problem_entities = []
    histories = []
    preveious_exists = 0
    result = []
    broken_ip_domains = []
    skip_item = False

    extracted = await extract_all(entities, browser, 5)

    for item, (data, is_broken) in zip(entities, extracted):
        
        # print(f"Обрабатывание {item.id}")
        guide = item.guide

        domain = get_domain(guide.url)
        if domain in broken_ip_domains:
            continue

            
        previous = await session.scalar(
        select(EntityData)
        .where(EntityData.entity_id == item.id)
        .order_by(EntityData.created_at.desc())
        .limit(1)
        )

        differences = 0

       
        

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
                problem_entities.append(item.id)
                selectors = guide.selectors or []

                if isinstance(selectors, dict):
                    selectors = [
                        {"key": key, **value}
                        for key, value in selectors.items()
                        if isinstance(value, dict)
                    ]

               
                selector = next(
                    (s for s in selectors if s.get("key") == field["key"]),
                    None
                )


                if selector and selector.get("method") == "not_in_stock":
                    result.append({
                        "entity_id": item.id,
                        "entity_title": item.title,
                        "key": field["key"],
                        "url": guide.url,
                        "history_value": None,
                        "differences": None,
                        "final": f"Внимание! Данные для поля «{field['key']}» указывают на отсутствие товара в наличии. Рекомендуем проверить страницу позже."
                    })
                    continue

                # broken_selectors = [
                #     s for s in selectors
                #     if s.get("selector") is None
                # ]

                # if not broken_selectors:
                #     continue

                print("Упс! Данные для парсера изменились, уже исправляем")

                ques = Question(
                    text=guide.text_in_prompt,
                    url=guide.url,
                    title=item.title,
                )

                new_item = await update_entity_from_url(
                    ques=ques,
                    session=session,
                    browser=browser,
                    entity_to_update=item,
                    cangetnull=True
                )

                guide = new_item.guide
                item = new_item


                if has_techerror(guide):
                    broken_ip_domains.append(domain)
                    skip_item = True
                    break

                data, is_broken = await extract_data(guide, browser)



            if skip_item:
                continue


            key = field["key"]

            new_value = next((x["value"] for x in data if x["key"] == key), None)
            old_value = next((x["value"] for x in previous.fields if x["key"] == key), None)

            history = EntityData(entity_id=item.id, fields=data)
            if old_value == None:
                old_value = new_value
            if previous:
                preveious_exists += 1


                if field["data_type"] in ["float", "int", "integer"]:
                    

                    
                    if new_value is None or old_value is None:
                        continue

                    
                    if data_type == "float":
                        new_value = float(new_value)
                        old_value = float(old_value)
                    else:
                        new_value = int(new_value)
                        old_value = int(old_value)

                    if new_value != old_value:
                        histories.append(history)

                    differences = new_value - old_value
                    
                    result.append({
                            "entity_id": item.id,
                            "key": field["key"],
                            "entity_title": item.title,
                            "url": guide.url,
                            "history_value": new_value,
                            "differences": differences,
                            "final": f"Ваши данные изменились на {differences} за последнее обновление"
                            })
                
                elif field["data_type"] in ["string", "str"]:
                    
                    if new_value is None or old_value is None:
                        continue

                    if new_value != old_value:
                        history = EntityData(entity_id=item.id, fields=data)
                        histories.append(history)

                    differences = new_value
                    if old_value == new_value:
                        result.append({
                            "entity_id": item.id,
                            "history_value": new_value,
                            "entity_title": item.title,
                            "url": guide.url,
                            "key": field["key"],
                            "differences": differences,
                            "final": f"Ваши данные {differences} Не изменились за последнее обновление "
                            })
                    else:
                        result.append({
                                "entity_id": item.id,
                                "history_value": new_value,
                                "entity_title": item.title,
                                "key": field["key"],
                                "differences": differences,
                                "final": f"Ваши данные из:{old_value} стали:{differences} за последнее обновление"
                                })
                        

            else:
                histories.append(history)
    
    return result, histories, preveious_exists, problem_entities






async def update_one_history_serv(session: SessionDep, entity_id: int, browser):
    histories = []
    no_changed_history = []
    result = []
    differences = None

    entity_result = await session.execute(
        select(Entity)
        .options(selectinload(Entity.guide))
        .where(Entity.id == entity_id)
    )
    
    entity = entity_result.scalar_one_or_none()
    if entity is None:
        raise HTTPException(
        status_code=404,
        detail="Entity не найдена"
    )


    previous = await session.scalar(
        select(EntityData)
        .where(EntityData.entity_id == entity.id)
        .order_by(EntityData.created_at.desc())
        .limit(1)
        )
    guide = entity.guide

    data, is_broken = await extract_data(guide, browser)

    changed = False
    history = EntityData(entity_id=entity.id, fields=data)

    for field in entity.fields:
        key = field["key"]

        new_value = next(
            (x["value"] for x in data if x["key"] == key),
            None
        )

        if previous:
            old_value = next(
                (x["value"] for x in previous.fields if x["key"] == key),
                None
            )

            if old_value != new_value:
                changed = True

            if new_value is None or old_value is None:
                continue

            if field["data_type"] in ["float", "int", "integer"]:
                if field["data_type"] == "float":
                    new_value = float(new_value)
                    old_value = float(old_value)
                else:
                    new_value = int(new_value)
                    old_value = int(old_value)

                differences = new_value - old_value

            else:
                differences = new_value

            if new_value == old_value:
                result.append({
                    "key": key,
                    "history_value": new_value,
                    "old_value": old_value,
                    "differences": differences,
                    "final": "нет изменений"
                })
            else:
                result.append({
                    "key": key,
                    "history_value": new_value,
                    "old_value": old_value,
                    "differences": differences,
                    "final": f"изменилось на {differences}"
                })

        else:
            result.append({
                "key": key,
                "history_value": new_value,
                "final": f"Ваша история: {new_value}"
            })

    if changed:
        histories.append(history)
    else:
        no_changed_history.append(history)

    return result, histories, no_changed_history