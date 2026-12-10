from __future__ import annotations

from datetime import date, datetime, time

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String, Time, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from nhl.db import Base
from nhl.models.team import Team


class Game(Base):
    __tablename__ = "game"
    __table_args__ = (UniqueConstraint("game_date", "visitor_id", "home_id"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    season_id: Mapped[str] = mapped_column(String)
    game_date: Mapped[date] = mapped_column(Date, index=True)
    start_time: Mapped[time | None] = mapped_column(Time)
    visitor_id: Mapped[int] = mapped_column(ForeignKey("team.id"))
    home_id: Mapped[int] = mapped_column(ForeignKey("team.id"))
    game_type: Mapped[int] = mapped_column(Integer, default=2)
    source_game_id: Mapped[str | None] = mapped_column(String)
    import_seq: Mapped[int] = mapped_column(Integer)
    updated_at: Mapped[datetime] = mapped_column(DateTime)
    visitor: Mapped[Team] = relationship(foreign_keys=[visitor_id])
    home: Mapped[Team] = relationship(foreign_keys=[home_id])
