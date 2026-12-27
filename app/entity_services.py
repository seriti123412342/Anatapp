from db.models import *
from app.schemas import *
from db.db import SessionDep
from ai.ai_prompts import *
from ai.ai import ask_ai
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from urllib.parse import urlparse


from urllib.parse import urlparse
from fastapi import HTTPException

from .services import *



async def build_entity_and_history_from_url(ques: Question, session: SessionDep, page, browser):
    url = str(ques.url)
    
    await page.goto(url, wait_until="domcontentloaded", timeout=30000)

    await page.wait_for_timeout(5000)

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




# async def update_entity(session: SessionDep, entity_id: int, endpoint_url: str):

#     entity = await session.scalar(select(Entity).options(selectinload(Entity.guide)).where(Entity.id == entity_id))
    
    
#     if entity is None:
#         raise HTTPException(status_code=404, detail="Entity не найдена")

#     if entity.guide is None:
#         raise HTTPException(status_code=404, detail="Guide не найден")

#     ques = Question(text=entity.guide.text_in_prompt, url=entity.guide.url)
    
#     async with async_playwright() as p:
#         browser = await p.chromium.connect_over_cdp(endpoint_url)
       
#         new_entity = await update_entity_from_url(ques, session, browser, entity, False)
#         data, is_broken = await extract_data(entity.guide, browser)

#         await browser.close()
#     history = EntityData(entity_id=entity.id, fields=data, entity=entity)
