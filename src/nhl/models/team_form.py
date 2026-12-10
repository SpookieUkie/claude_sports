from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import Date, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from nhl.db import Base


class TeamForm(Base):
    """One team row of covers.com's printsheet (the 'NHL Matchups' tab)."""

    __tablename__ = "team_form"
    form_date: Mapped[date] = mapped_column(Date, primary_key=True)
    team_id: Mapped[int] = mapped_column(ForeignKey("team.id"), primary_key=True)
    season_w: Mapped[int | None] = mapped_column(Integer)
    season_l: Mapped[int | None] = mapped_column(Integer)
    season_ol: Mapped[int | None] = mapped_column(Integer)
    season_sl: Mapped[int | None] = mapped_column(Integer)
    season_gfa: Mapped[float | None] = mapped_column(Float)
    season_gaa: Mapped[float | None] = mapped_column(Float)
    pp_pct: Mapped[float | None] = mapped_column(Float)
    pk_pct: Mapped[float | None] = mapped_column(Float)
    ha_w: Mapped[int | None] = mapped_column(Integer)
    ha_l: Mapped[int | None] = mapped_column(Integer)
    ha_ol: Mapped[int | None] = mapped_column(Integer)
    ha_sl: Mapped[int | None] = mapped_column(Integer)
    ha_gfa: Mapped[float | None] = mapped_column(Float)
    ha_gaa: Mapped[float | None] = mapped_column(Float)
    l5_w: Mapped[int | None] = mapped_column(Integer)
    l5_l: Mapped[int | None] = mapped_column(Integer)
    l5_ol: Mapped[int | None] = mapped_column(Integer)
    l5_sl: Mapped[int | None] = mapped_column(Integer)
    l5_gfa: Mapped[float | None] = mapped_column(Float)
    l5_gaa: Mapped[float | None] = mapped_column(Float)
    streak_su: Mapped[str | None] = mapped_column(String)
    streak_ou: Mapped[str | None] = mapped_column(String)
    fetched_at: Mapped[datetime] = mapped_column(DateTime)
