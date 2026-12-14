from unittest import result

from fastapi import FastAPI, HTTPException, APIRouter, Depends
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
from fastapi import Request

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
    async with async_playwright() as p:
        endpoint_url = request.app.state.endpoint_url
        browser = await p.chromium.connect_over_cdp(endpoint_url)
        data, is_broken = await extract_data(guide, browser)

    history = EntityData(entity_id=entity.id, fields=data)

    for field in entity.fields:
            key = field["key"]

            new_value = next((x["value"] for x in data if x["key"] == key), None)
            old_value = next((x["value"] for x in previous.fields if x["key"] == key), None)


            if old_value != new_value:
                histories.append(history)
            else:
                no_changed_history.append(history)

            if previous:    
                if field["data_type"] in ["float", "int", "integer"]:
                    if new_value is None or old_value is None:
                        continue

                    if field["data_type"] == "float":
                        new_value = float(new_value)
                        old_value = float(old_value)
                    else:
                        new_value = int(new_value)
                        old_value = int(old_value)

                    
                    differences = new_value - old_value
                    if new_value == old_value:
                        result.append({
                            "key": field["key"],
                            "history_value": new_value,
                            "differences": differences,
                            "final": "нет изменений"
                            })
                    else:
                        result.append({
                            "key": field["key"],
                            "history_value": new_value,
                            "differences": differences,
                            "final": f"изменилось на {differences}"
                            })
                else:
                    differences = new_value
                    if old_value == new_value:
                        result.append({
                            "key": field["key"],
                            "history_value": new_value,
                            "differences": differences,
                            "final": "нет изменений"
                            })
                    else:
                        result.append({
                            "key": field["key"],
                            "history_value": new_value,
                            "differences": differences,
                            "final": f"изменилось на {differences}"
                            })
            else:
                result.append({
                    "key": field["key"],
                    "history_value": new_value,
                    "final": f"Ваша история: {new_value}"
                    })
    session.add_all(histories)
    await session.commit()

    return {
        "histories": histories,
        "no_changed_history": no_changed_history,
        "result": result,
        }