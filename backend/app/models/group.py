from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy.orm import Mapped, relationship

from app.core.database import Base
from db import schema

if TYPE_CHECKING:
    from app.models.expense import Expense
    from app.models.settlement import Settlement
    from app.models.user import User


class Group(Base):
    __table__ = schema.groups

    id: Mapped[uuid.UUID]
    name: Mapped[str]
    created_at: Mapped[datetime]

    members: Mapped[list[GroupMember]] = relationship(
        "GroupMember", back_populates="group", cascade="all, delete-orphan"
    )
    expenses: Mapped[list[Expense]] = relationship(
        "Expense", back_populates="group", cascade="all, delete-orphan"
    )
    settlements: Mapped[list[Settlement]] = relationship(
        "Settlement", back_populates="group", cascade="all, delete-orphan"
    )


class GroupMember(Base):
    __table__ = schema.group_members

    group_id: Mapped[uuid.UUID]
    user_id: Mapped[uuid.UUID]
    joined_at: Mapped[datetime]

    group: Mapped[Group] = relationship("Group", back_populates="members")
    user: Mapped[User] = relationship("User", back_populates="group_memberships")
