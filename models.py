from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from datetime import datetime, timezone

from sqlalchemy import ForeignKey, Table, Column, CheckConstraint, String, JSON
from sqlalchemy import DateTime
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


class Entity(Base):
    __tablename__ = "entity"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(unique=True, nullable=True)
    fields: Mapped[list[dict]] = mapped_column(JSON)
    history: Mapped[list["EntityData"]] = relationship(back_populates="entity", cascade="all, delete-orphan")
    guide: Mapped["Guide"] = relationship(back_populates="entity", cascade="all, delete-orphan")
    

class Guide(Base):
    __tablename__ = "guide"

    id: Mapped[int] = mapped_column(primary_key=True)
    entity_id: Mapped[int] = mapped_column(ForeignKey("entity.id", ondelete="CASCADE"))
    url: Mapped[str]
    selectors: Mapped[dict] = mapped_column(JSON)
    entity: Mapped["Entity"] = relationship(back_populates="guide")
    text_in_prompt: Mapped[str] = mapped_column()

class EntityData(Base):
    __tablename__ = "entitydata"

    id: Mapped[int] = mapped_column(primary_key=True)

    entity_id: Mapped[int] = mapped_column(ForeignKey("entity.id", ondelete="CASCADE"))
    fields: Mapped[list[dict]] = mapped_column(JSON)
  
    entity: Mapped["Entity"] = relationship(back_populates="history")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )
