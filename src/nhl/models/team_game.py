from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from nhl.db import Base


class TeamGame(Base):
    """One team's line for one game (nhl.com stats goals-by-period, game report).

    Used to compute 1st-period over/under records and to settle plays."""

    __tablename__ = "team_game"
    season_id: Mapped[str] = mapped_column(String, index=True)
    nhl_game_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    team_id: Mapped[int] = mapped_column(ForeignKey("team.id"), primary_key=True)
    game_date: Mapped[date] = mapped_column(Date, index=True)
    home_road: Mapped[str] = mapped_column(String)  # "H" or "R"
    opponent_abbrev: Mapped[str | None] = mapped_column(String)
    gf: Mapped[int] = mapped_column(Integer)
    ga: Mapped[int] = mapped_column(Integer)
    gf_p1: Mapped[int] = mapped_column(Integer)
    ga_p1: Mapped[int] = mapped_column(Integer)
    fetched_at: Mapped[datetime] = mapped_column(DateTime)
