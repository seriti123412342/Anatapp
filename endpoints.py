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
async def update_history(session: SessionDep, user: IntegerFieldSchema, browser: BrowserDep):
    result, histories, preveious_exists = await update_histories(session, user, browser)
    session.add_all(histories)
    await session.commit()

    if preveious_exists > 0:        
        return {"result": result,
                "histories": histories,}
        
    

    return {"histories": histories}
    

