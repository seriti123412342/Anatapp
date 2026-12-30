from pydantic import BaseModel, Field, HttpUrl
from typing import Literal

class Question(BaseModel):
    text: str
    url: HttpUrl
    title: str | None = None




class FieldSchema(BaseModel):
    key: str
    name: str
    description: str
    data_type: Literal["string", "integer", "float", "boolean"]
    unit: str | None = None
    required: bool


class EntitySchema(BaseModel):
    fields: list[FieldSchema]


class BookSchema(BaseModel):
    id: int
    title: str

class LimitSchema(BaseModel):
    limit: int = 10


class EntityIdSchema(BaseModel):
    id: int


from enum import Enum

class HistoryPeriod(str, Enum):
    day = "day"
    week = "week"
    month = "month"
    all = "all"

class QuestionType(str, Enum):
    url = "url"
    text = "text"
    title = "title"
    all = "all"


class UpdateQuestion(BaseModel):
    title: str | None = None
    url: HttpUrl | None = None
    text: str | None = None