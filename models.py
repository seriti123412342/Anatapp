from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from datetime import datetime, timezone
from pwdlib import PasswordHash
from sqlalchemy import ForeignKey, Table, Column, CheckConstraint, String, JSON

class Base(DeclarativeBase):
    pass

"""
some fields or automatizated is here!!
"""

def ManyToMany(firstmodel, secondmodel):
    """
    Specify the __tablename__ values of both models.
    Use the following format:
    argument1=the current model
    argument2=the one you want to connect with
    """

    first_second = Table(
        f"{firstmodel}_{secondmodel}",
        Base.metadata,
        Column(f"{firstmodel}_id", ForeignKey(f"{firstmodel}.id"), primary_key=True),
        Column(f"{secondmodel}_id", ForeignKey(f"{secondmodel}.id"), primary_key=True),
    )
    
    return relationship(secondary=first_second)



def autoForeignKey(data, column="id"):
    """
    on data-write model whats you want did: ForeignKey("some.id")
    """
    foreignid = f"{data.__tablename__}.{column}"
    return ForeignKey(foreignid)

password_hash = PasswordHash.recommended()

 
class UserModel(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str | None] = mapped_column(unique=True, index=True, nullable=True)
    full_name: Mapped[str | None] = mapped_column(nullable=True)
    is_active: Mapped[bool] = mapped_column(default=True)
    age: Mapped[int] = mapped_column()

class Entity(Base):
    __tablename__ = "entity"

    id: Mapped[int] = mapped_column(primary_key=True)
    fields: Mapped[list[dict]] = mapped_column(JSON)
    history: Mapped[list["EntityData"]] = relationship(back_populates="entity")
    guide: Mapped["Guide"] = relationship(back_populates="entity")
    user_id: Mapped[int] = mapped_column(autoForeignKey(UserModel))

class Guide(Base):
    __tablename__ = "guide"

    id: Mapped[int] = mapped_column(primary_key=True)
    entity_id: Mapped[int] = mapped_column(autoForeignKey(Entity))
    url: Mapped[str]
    selectors: Mapped[dict] = mapped_column(JSON)
    entity: Mapped["Entity"] = relationship(back_populates="guide")
    text_in_prompt: Mapped[str] = mapped_column()

class EntityData(Base):
    __tablename__ = "entitydata"

    id: Mapped[int] = mapped_column(primary_key=True)

    entity_id: Mapped[int] = mapped_column(autoForeignKey(Entity))
    fields: Mapped[list[dict]] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(default=datetime.now)
    entity: Mapped["Entity"] = relationship(back_populates="history")
    guide: Mapped["Guide"] = relationship(back_populates="history")
    
class BookModel(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column()