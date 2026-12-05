from pydantic import BaseModel, Field, HttpUrl
from typing import Literal

class Question(BaseModel):
    text: str
    url: HttpUrl



class IntegerFieldSchema(BaseModel):
    data: int
    data2: int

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


class UserSchema(BaseModel):
    hashed_password: str
    username: str
    email: str
    is_active: bool
    age: int