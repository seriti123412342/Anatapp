from unittest import result
from fastapi import FastAPI, HTTPException, APIRouter, Depends, Request
from ai.ai import *
from app.schemas import  Question
from db.db import setup_database, SessionDep, BrowserDep
from sqlalchemy import select
from typing import List
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy import cast
from sqlalchemy.dialects.postgresql import JSONB
from db.models import *
from patchright.async_api import Browser, async_playwright
from ai.ai_prompts import *
from .services import *
import time
from seleniumbase import sb_cdp
from urllib.parse import urlparse
import httpx
from bs4 import BeautifulSoup
import re


router = APIRouter()
sb = sb_cdp.Chrome()
endpoint_url = sb.get_endpoint_url()



@router.post("/create_entity", tags=["For User"])
async def create_entity(ques: Question, session: SessionDep, request: Request):
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp(endpoint_url)
        context = browser.contexts[0]
        page = await context.new_page()

        #Пожалуйста, пишите хоть немного подробный промт что вы хотите, если вы хотите, например цену за месяц,а не целиком сразу, пишите "отслеживай цену за месяц"
        entity, guide, history = await build_entity_and_history_from_url(ques, session, page, browser)
        await page.close()
    return {
            "entity": entity,
            "guide": guide, 
            "history": history
            }



@router.post("/update_histories", tags=["For User"])
async def update_history(session: SessionDep, request: Request):
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp(endpoint_url)
        page = browser.contexts[0].pages[0]

        result, histories, preveious_exists, problem_entities = await update_histories(session, page, browser)
        await browser.close()

    session.add_all(histories)
    await session.commit()

    if preveious_exists > 0:        
        return {"result": result,
                "histories": histories,
                 "problem_entities": problem_entities}
    
    return {"histories": histories, "problem_entities": problem_entities}
    

@router.post("/update_one_history/{entity_id}", tags=["For User"])
async def update_one_history(session: SessionDep, entity_id: int):
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp(endpoint_url)

        context = browser.contexts[0]
        page = await context.new_page()

        try:
            result, histories, no_changed_history = await update_one_history_serv(session, entity_id, browser)
        finally:
            await page.close()
        await browser.close()

    session.add_all(histories)
    await session.commit()

    return {
        "histories": histories,
        "no_changed_history": no_changed_history,
        "result": result,
    }


@router.post("/update_entity/{entity_id}", tags=["For User"])
async def update_entity(session: SessionDep, entity_id: int):
    entity = await session.scalar(select(Entity).options(selectinload(Entity.guide)).where(Entity.id == entity_id))
    
    
    if entity is None:
        raise HTTPException(status_code=404, detail="Entity не найдена")

    if entity.guide is None:
        raise HTTPException(status_code=404, detail="Guide не найден")

    ques = Question(text=entity.guide.text_in_prompt, url=entity.guide.url)
    
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp(endpoint_url)
       
        new_entity = await update_entity_from_url(ques, session, browser, entity, False)
        data, is_broken = await extract_data(entity.guide, browser)

        await browser.close()
    history = EntityData(entity_id=entity.id, fields=data, entity=entity)

    session.add(history)
    await session.commit()

    return {
    "new_entity": {
        "id": new_entity.id,
        "title": new_entity.title,
        "fields": new_entity.fields,
        "guide": {
            "url": new_entity.guide.url,
            "selectors": new_entity.guide.selectors,
            "text_in_prompt": new_entity.guide.text_in_prompt
        }
    },
    "history": {
        "id": history.id,
        "fields": history.fields,
        "created_at": history.created_at.isoformat()
            if history.created_at else None
    }
}


@router.get("/get_entity/{entity_id}", tags=["For Dev"])
async def get_one_entity(entity_id: int, session: SessionDep):
    entity = await session.scalar(select(Entity).options(selectinload(Entity.guide)).where(Entity.id == entity_id))

    return {
        "entity": entity,
    }



@router.get("/get_entity", tags=["For Dev"])
async def get_entities(session: SessionDep):
    entities = await session.scalars(
        select(Entity)
        .options(
            selectinload(Entity.guide),
            
        )
        .order_by(Entity.id.asc())
    )

    return {
        "entities": entities.all()
    }




@router.post("/fixed_ip_problems_entity", tags=["For User"])
async def fixed_entity(session: SessionDep, limit: LimitSchema):
    histories = []
    all_items = []
    blocked_domain = []

    query = (select(Entity).join(Entity.guide).where(cast(Guide.selectors, JSONB).contains([{"method": "techerror"}])).options(selectinload(Entity.guide)))

    result = await session.execute(query)
    entities = result.scalars().all()

    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp(endpoint_url)
        for item in entities:
            guide = item.guide
            domain = get_domain(guide.url)

            if domain in blocked_domain:
                continue

            ques = Question(text=guide.text_in_prompt, url=guide.url, title=item.title)

            new_item = await update_entity_from_url(
                ques=ques,
                session=session,
                browser=browser,
                entity_to_update=item,
                cangetnull=True
            )
            guide = new_item.guide

            if any(selector.get("method") == "techerror" for selector in guide.selectors):
                blocked_domain.append(domain)
            all_items.append(new_item)



            data, is_broken = await extract_data(guide, browser)
            history = EntityData(entity_id=new_item.id, fields=data, entity=new_item)

            histories.append(history)

    session.add_all(histories)
    await session.commit()

    
    return {
        "updated_items": all_items,
        "New_histories": histories
    }

@router.delete("/delete_entity/{entity_id}", tags=["For User"])
async def delete_entity(entity_id, session: SessionDep):
    entity = await session.scalar(select(Entity).where(Entity.id == entity_id.id))
    if not entity:
        raise HTTPException(status_code=404, detail="Entity не найдена")
    await session.delete(entity)
    await session.commit()

    return {
        "status": "ok",
        "final": f"Entity {entity_id} успешно удалена"
    }



@router.patch("/update_url_and_prompt/{entity_id}")
async def update_url_and_prompt(
    q: Question,
    sess: SessionDep,
    entity_id: int
):
    entity = await sess.scalar(
        select(Entity)
        .options(selectinload(Entity.guide))
        .where(Entity.id == entity_id)
    )

    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")

    entity.title = q.title
    entity.guide.url = str(q.url)
    entity.guide.text_in_prompt = q.text

    await sess.commit()

    return {
        "message": "Entity and Guide updated successfully",
        "entity_id": entity.id,
        "title": entity.title,
        "url": entity.guide.url,
        "text_in_prompt": entity.guide.text_in_prompt
    }