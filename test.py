from unittest import result

from fastapi import FastAPI, HTTPException, APIRouter, Depends
from ai.ai import *
import uvicorn
from schemas import *
from datetime import timezone, datetime
from db import *
router = APIRouter()
from sqlalchemy import select
from typing import List
from sqlalchemy import select
from sqlalchemy.orm import selectinload
import requests
from models import *
from playwright.async_api import async_playwright
from ai.ai_prompts import *
from services import *
import time


import asyncio


