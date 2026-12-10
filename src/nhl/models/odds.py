from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import Date, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from nhl.db import Base

MARKETS = ("game", "p1")


class OddsSnapshot(Base):
    __tablename__ = "odds_snapshot"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    odds_date: Mapped[date] = mapped_column(Date, index=True)
    market: Mapped[str] = mapped_column(String)
    fetched_at: Mapped[datetime] = mapped_column(DateTime)
    source_url: Mapped[str] = mapped_column(String)
    lines: Mapped[list[OddsLine]] = relationship(back_populates="snapshot", cascade="all, delete-orphan")


class OddsLine(Base):
    __tablename__ = "odds_line"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    snapshot_id: Mapped[int] = mapped_column(ForeignKey("odds_snapshot.id"))
    team_id: Mapped[int] = mapped_column(ForeignKey("team.id"))
    game_id: Mapped[int | None] = mapped_column(ForeignKey("game.id"))
    start_time_text: Mapped[str | None] = mapped_column(String)
    spread_line: Mapped[float | None] = mapped_column(Float)
    spread_price: Mapped[int | None] = mapped_column(Integer)
    moneyline: Mapped[int | None] = mapped_column(Integer)
    total_line: Mapped[float | None] = mapped_column(Float)
    total_price: Mapped[int | None] = mapped_column(Integer)
    snapshot: Mapped[OddsSnapshot] = relationship(back_populates="lines")
