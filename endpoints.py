from unittest import result

from fastapi import FastAPI, HTTPException, APIRouter, Depends, Request
from ai.ai import *
import uvicorn
from schemas import BookSchema, Question
from datetime import timezone, datetime
from db import setup_database, SessionDep, BrowserDep
router = APIRouter()
from sqlalchemy import select
from typing import List
from sqlalchemy import select
from sqlalchemy.orm import selectinload
import requests
from models import *
from patchright.async_api import Browser, async_playwright
from ai.ai_prompts import *
from services import *
import time
from seleniumbase import sb_cdp


sb = sb_cdp.Chrome()
endpoint_url = sb.get_endpoint_url()

import httpx
from bs4 import BeautifulSoup


import re


@router.post("/create_entity")
async def create_entity(ques: Question, session: SessionDep, request: Request):
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp(endpoint_url)
        context = browser.contexts[0]
        page = await context.new_page()

        entity, guide, history = await build_entity_and_history_from_url(ques, session, page, browser)
        await browser.close()
    return {
            "entity": entity,
            "guide": guide, 
            "history": history
            }



@router.post("/update_histories")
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
    

@router.post("/update_one_history/{entity_id}")
async def update_one_history(
    session: SessionDep,
    entity_id: int,
    request: Request
):
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp(endpoint_url)

        context = browser.contexts[0]
        page = await context.new_page()

        try:
            result, histories, no_changed_history = await update_one_history_serv(
                session, entity_id, browser
            )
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


@router.post("/update_entity/{entity_id}")
async def update_entity(session: SessionDep, entity_id: int, request: Request):
    entity = await session.scalar(
    select(Entity).options(selectinload(Entity.guide)).where(Entity.id == entity_id)
    )

    
    if entity is None:
        raise HTTPException(status_code=404, detail="Entity не найдена")

    if entity.guide is None:
        raise HTTPException(status_code=404, detail="Guide не найден")

    ques = Question(
        text=entity.guide.text_in_prompt,
        url=entity.guide.url
        )
    
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp(endpoint_url)
        page = browser.contexts[0].pages[0]
        new_entity = await update_entity_from_url(ques, session, browser, entity, False)
        await browser.close()

    return {
        "new_entity": new_entity,
    }

@router.get("/get_entity/{entity_id}")
async def get_one_entity(entity_id: int, session: SessionDep):
    entity = await session.scalar(select(Entity).options(selectinload(Entity.guide)).where(Entity.id == entity_id))

    return {
        "entity": entity,
    }

@router.get("/get_entity")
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


@router.post("/fixed_ip_problems_entity")
async def fixed_entity(session: SessionDep, limit: LimitSchema):
    pass

@router.delete("/delete_entity")
async def delete_entity(ent_id: EntityIdSchema, session: SessionDep):
    entity = await session.scalar(select(Entity).where(Entity.id == ent_id.id))
    if not entity:
        raise HTTPException(status_code=404, detail="Entity не найдена")
    await session.delete(entity)
    await session.commit()

    return {
        "status": "ok",
        "final": f"Entity {ent_id} успешно удалена"
    }