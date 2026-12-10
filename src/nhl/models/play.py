from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, Float, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from nhl.db import Base


class Play(Base):
    """An OVER 1.5 signal, recorded on the day it fired and settled from NHL game lines."""

    __tablename__ = "play"
    __table_args__ = (UniqueConstraint("game_id"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    game_id: Mapped[int] = mapped_column(ForeignKey("game.id"))
    game_date: Mapped[date] = mapped_column(Date, index=True)
    pct: Mapped[float] = mapped_column(Float)  # % chance 1P over when recorded
    threshold: Mapped[float] = mapped_column(Float)
    line: Mapped[float] = mapped_column(Float, default=1.5)
    price: Mapped[int | None] = mapped_column(Integer)  # American odds; None -> settled at -110
    stake: Mapped[float] = mapped_column(Float, default=1.0)
    taken: Mapped[bool] = mapped_column(Boolean, default=True)
    note: Mapped[str | None] = mapped_column(String)
    status: Mapped[str] = mapped_column(String, default="pending")  # pending | won | lost | push
    p1_goals: Mapped[int | None] = mapped_column(Integer)
    units: Mapped[float | None] = mapped_column(Float)
    recorded_at: Mapped[datetime] = mapped_column(DateTime)
    settled_at: Mapped[datetime | None] = mapped_column(DateTime)
