from unittest import result
from fastapi import FastAPI, HTTPException, APIRouter, Request
from ai.ai import *
from app.schemas import  Question
from db.db import  SessionDep, BrowserDep
from sqlalchemy import select
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import JSONB
from db.models import *
from patchright.async_api import async_playwright
from ai.ai_prompts import *

from app.history_services import *
import time
from seleniumbase import sb_cdp
import httpx
import re


router = APIRouter()




@router.post("/update_histories", tags=["For User"])
async def update_histories(session: SessionDep, request: Request):
    async with async_playwright() as p:
        endpoint_url = request.app.state.endpoint_url
        browser = await p.chromium.connect_over_cdp(endpoint_url)
        page = browser.contexts[0].pages[0]

        result, histories, preveious_exists, problem_entities = await update_histories_servc(session, page, browser)
        

    session.add_all(histories)
    await session.commit()

    if preveious_exists > 0:        
        return {"result": result,
                "change_histories": histories,
                 "problem_entities": problem_entities}
    
    return {"histories": histories, "problem_entities": problem_entities}


    

@router.post("/update_one_history/{entity_id}", tags=["For User"])
async def update_one_history(session: SessionDep, entity_id: int, request: Request):
    async with async_playwright() as p:
        endpoint_url = request.app.state.endpoint_url
        browser = await p.chromium.connect_over_cdp(endpoint_url)

        context = browser.contexts[0]
        page = await context.new_page()

        try:
            result, histories, no_changed_history = await update_one_history_serv(session, entity_id, browser)
        finally:
            await page.close()
        

    session.add_all(histories)
    await session.commit()

    return {
        "histories": histories,
        "no_changed_history": no_changed_history,
        "result": result,
    }




from datetime import datetime, timedelta, timezone

@router.get("/history/{entity_id}")
async def get_history(
    entity_id: int,
    session: SessionDep,
    period: HistoryPeriod = HistoryPeriod.all
):
    now = datetime.now(timezone.utc)

  

    
    if period == HistoryPeriod.day:
        date_from = now - timedelta(days=1)
    elif period == HistoryPeriod.week:
        date_from = now - timedelta(days=7)
    elif period == HistoryPeriod.month:
        date_from = now - timedelta(days=30)
    else:
        date_from = None

    query = select(EntityData).where(
        EntityData.entity_id == entity_id
    )

    if date_from:
        query = query.where(EntityData.created_at >= date_from)

    query = query.order_by(EntityData.created_at.desc())

    result = await session.scalars(query)
    histories = result.all()


    return [
        {
            "id": item.id,
            "fields": item.fields,
            "created_at": item.created_at.isoformat()
                if item.created_at else None,
        }
        for item in histories
    ]