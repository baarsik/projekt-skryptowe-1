from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy.orm import Mapped, relationship

from app.core.database import Base
from db import schema

if TYPE_CHECKING:
    from app.models.expense import Expense, ExpenseSplit
    from app.models.group import GroupMember
    from app.models.settlement import Settlement


class User(Base):
    __table__ = schema.users

    id: Mapped[uuid.UUID]
    name: Mapped[str]
    username: Mapped[str]
    email: Mapped[str]
    password_hash: Mapped[str]
    created_at: Mapped[datetime]

    group_memberships: Mapped[list[GroupMember]] = relationship(
        "GroupMember", back_populates="user", cascade="all, delete-orphan"
    )
    expenses: Mapped[list[Expense]] = relationship(
        "Expense", back_populates="payer", foreign_keys="Expense.payer_id"
    )
    splits: Mapped[list[ExpenseSplit]] = relationship(
        "ExpenseSplit", back_populates="debtor", foreign_keys="ExpenseSplit.debtor_id"
    )
    sent_settlements: Mapped[list[Settlement]] = relationship(
        "Settlement",
        back_populates="sender",
        foreign_keys="Settlement.sender_id",
    )
    received_settlements: Mapped[list[Settlement]] = relationship(
        "Settlement",
        back_populates="receiver",
        foreign_keys="Settlement.receiver_id",
    )


class RevokedToken(Base):
    __table__ = schema.revoked_tokens

    id: Mapped[uuid.UUID]
    jti: Mapped[str]
    user_id: Mapped[uuid.UUID | None]
    revoked_at: Mapped[datetime]
    expires_at: Mapped[datetime | None]


class PasswordResetToken(Base):
    __table__ = schema.password_reset_tokens

    id: Mapped[uuid.UUID]
    user_id: Mapped[uuid.UUID]
    token: Mapped[str]
    created_at: Mapped[datetime]
    expires_at: Mapped[datetime]
    used: Mapped[bool]

    user: Mapped[User] = relationship("User")
