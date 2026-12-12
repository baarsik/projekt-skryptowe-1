from __future__ import annotations

import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy.orm import Mapped, relationship

from app.core.database import Base
from db import schema

if TYPE_CHECKING:
    from app.models.group import Group
    from app.models.user import User


class Settlement(Base):
    __table__ = schema.settlements

    id: Mapped[uuid.UUID]
    group_id: Mapped[uuid.UUID]
    sender_id: Mapped[uuid.UUID]
    receiver_id: Mapped[uuid.UUID]
    amount: Mapped[Decimal]
    status: Mapped[int]
    occurred_on: Mapped[date]
    created_at: Mapped[datetime]
    updated_at: Mapped[datetime]

    group: Mapped[Group] = relationship("Group", back_populates="settlements")
    sender: Mapped[User] = relationship(
        "User",
        back_populates="sent_settlements",
        foreign_keys=[schema.settlements.c.sender_id],
    )
    receiver: Mapped[User] = relationship(
        "User",
        back_populates="received_settlements",
        foreign_keys=[schema.settlements.c.receiver_id],
    )
