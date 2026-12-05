from unittest import result

from fastapi import FastAPI, HTTPException, APIRouter, Depends
from ai.ai import *
import uvicorn
from schemas import *
from datetime import timezone, datetime
from db import setup_database, SessionDep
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


@router.get("/getsome", response_model=List[BookSchema])
async def get_entity(session: SessionDep, limit: int, offset: int, dontwannasee: str) -> IntegerFieldSchema:
    query = select(BookModel).limit(limit).offset(offset).where(BookModel.title != dontwannasee)
    result = await session.execute(query)
    return result.scalars().all()


@router.get("/get_datee")
async def get_some_data(session: SessionDep):
    query = select(BookModel).limit(10).offset(2)
    result = await session.execute(query)
    return result.scalars().all()


@router.post("/register_user", response_model=UserSchema)
async def register_user(user: UserSchema, session: SessionDep):
    existing_user = await session.execute(select(UserModel).where(UserModel.username == user.username))
    if existing_user.scalars().first():
        raise HTTPException(status_code=400, detail="Username already exists")

    new_user = UserModel(
        username=user.username,
        email=user.email,
        hashed_password=user.hashed_password,
        is_active=user.is_active,
        age=user.age
    )
    session.add(new_user)
    await session.commit()
    await session.refresh(new_user)
    return new_user