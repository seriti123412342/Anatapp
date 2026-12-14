from unittest import result

from fastapi import FastAPI, HTTPException, APIRouter, Depends, Request
from ai.ai import *
import uvicorn
from schemas import BookSchema, IntegerFieldSchema, Question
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


import httpx
from bs4 import BeautifulSoup


import re


@router.post("/create_entity")
async def create_entity(ques: Question, session: SessionDep, request: Request):
    async with async_playwright() as p:
        endpoint_url = request.app.state.endpoint_url

        browser = await p.chromium.connect_over_cdp(endpoint_url)
        page = browser.contexts[0].pages[0]

        entity, guide, history = await build_entity_and_history_from_url(ques, session, page, browser)
    return {
            "entity": entity,
            "guide": guide, 
            "history": history
            }



@router.post("/update_histories")
async def update_history(session: SessionDep, user: IntegerFieldSchema, request: Request):
    async with async_playwright() as p:
        endpoint_url = request.app.state.endpoint_url
        browser = await p.chromium.connect_over_cdp(endpoint_url)
        page = browser.contexts[0].pages[0]

        result, histories, preveious_exists = await update_histories(session, user, page, browser)
    session.add_all(histories)
    await session.commit()

    if preveious_exists > 0:        
        return {"result": result,
                "histories": histories,}
    
    return {"histories": histories}
    

@router.post("/update_one_history/{entity_id}")
async def update_one_history(session: SessionDep, entity_id: int, request: Request):
    async with async_playwright() as p:
        endpoint_url = request.app.state.endpoint_url
        browser = await p.chromium.connect_over_cdp(endpoint_url)

        result, histories, no_changed_history = await update_one_history_serv(session, entity_id, browser)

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
        endpoint_url = request.app.state.endpoint_url
        browser = await p.chromium.connect_over_cdp(endpoint_url)
        new_entity = await update_entity_from_url(ques, session, browser, entity)

    return {
        "new_entity": new_entity,
    }