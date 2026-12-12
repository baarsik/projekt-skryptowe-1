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


class Category(Base):
    __table__ = schema.categories

    id: Mapped[int]
    name: Mapped[str]

    expenses: Mapped[list[Expense]] = relationship(
        "Expense", back_populates="category"
    )


class Expense(Base):
    __table__ = schema.expenses

    id: Mapped[uuid.UUID]
    group_id: Mapped[uuid.UUID]
    payer_id: Mapped[uuid.UUID]
    category_id: Mapped[int]
    description: Mapped[str]
    total_amount: Mapped[Decimal]
    split_method: Mapped[str]
    occurred_on: Mapped[date]
    created_at: Mapped[datetime]

    group: Mapped[Group] = relationship("Group", back_populates="expenses")
    payer: Mapped[User] = relationship(
        "User", back_populates="expenses", foreign_keys=[schema.expenses.c.payer_id]
    )
    category: Mapped[Category] = relationship("Category", back_populates="expenses")
    splits: Mapped[list[ExpenseSplit]] = relationship(
        "ExpenseSplit", back_populates="expense", cascade="all, delete-orphan"
    )


class ExpenseSplit(Base):
    __table__ = schema.expense_splits

    id: Mapped[uuid.UUID]
    expense_id: Mapped[uuid.UUID]
    debtor_id: Mapped[uuid.UUID]
    amount_owed: Mapped[Decimal]

    expense: Mapped[Expense] = relationship("Expense", back_populates="splits")
    debtor: Mapped[User] = relationship(
        "User", back_populates="splits", foreign_keys=[schema.expense_splits.c.debtor_id]
    )
