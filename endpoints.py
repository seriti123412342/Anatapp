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
from playwright.async_api import Browser, async_playwright
from ai.ai_prompts import *
from services import *
import time



import httpx
from bs4 import BeautifulSoup


import re

@router.post("/create_entity")
async def create_entity(ques: Question, session: SessionDep, Browser: BrowserDep):
    entity, guide, history = await build_entity_and_history_from_url(ques, session, Browser)
    return {
            "entity": entity,
            "guide": guide, 
            "history": history
            }



@router.post("/update_entities")
async def update_entity(session: SessionDep, user: IntegerFieldSchema, browser: BrowserDep):
    e_d = await session.execute(select(Entity).where(Entity.user_id == user.data))
    entities = e_d.scalars().all()

    is_change_guide = False
    histories = []
    preveious_exists = 0
    result = []

    for item in entities:
        is_change_guide = False
        guide = item.guide

        previous = await session.scalar(
        select(EntityData)
        .where(EntityData.entity_id == item.id)
        .order_by(EntityData.created_at.desc())
        .limit(1)
        )

        differences = 0
 
        data = await extract_data(guide)

        for field in item.fields:
            value = next((x["value"] for x in data if x["key"] == field["key"]), None)
            data_type = field["data_type"]
            if data_type == "int" and not isinstance(value, int):
                is_change_guide = True
            elif data_type == "float" and not isinstance(value, (int, float)):
                is_change_guide = True
            elif data_type == "string" and not isinstance(value, str):
                is_change_guide = True
            if is_change_guide:
                break
        
        
        if is_change_guide is False:
            is_change_guide = is_changed_html_prompt(data=data)
        if is_change_guide:
                ques = Question(
                    text=item.guide.text_in_prompt,
                    url=item.guide.url
                    )
                item, guide = await build_entity_from_url(ques=ques, session=SessionDep, Browser=browser)
                data = await extract_data(guide)


        history = EntityData(entity_id=item.id, fields=data)
        histories.append(history)

        if previous:
            preveious_exists += 1
            for field in item.fields:
                key = field["key"]

                if field["data_type"] in ["float", "int"]:
                    new_value = next(x["value"] for x in data if x["key"] == key)
                    old_value = next(x["value"] for x in previous.fields if x["key"] == key)
                    differences = new_value - old_value
                    
                    result.append({
                            "entity_id": item.id,
                            "key": field["key"],
                            "differences": differences,
                            "final": f"Ваши данные изменились на {differences} за последнее обновление"
                            })
                
                elif field["data_type"] == "string":
                    old_value = next(x["value"] for x in previous.fields if x["key"] == key)
                    new_value = next(x["value"] for x in data if x["key"] == key)
                    differences = new_value

                    result.append({
                            "entity_id": item.id,
                            "key": field["key"],
                            "differences": differences,
                            "final": f"Ваши данные из:{old_value} стали:{differences} за последнее обновление"
                            })

    if preveious_exists > 0:        
        session.add_all(histories)
        
        await session.commit()
        return {"result": result,
                "histories": histories,}
    

    session.add_all(histories)

    await session.commit()
    return {"histories": histories}




@router.post("/createBook")
async def create_book(booksc: BookSchema, session: SessionDep):
    book = BookModel(title=booksc.title)
    session.add(book)
    await session.commit()
    await session.refresh(book)
    return book
