from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from nhl.db import Base

SPLITS = ("all", "home", "road")


class TeamPeriodStats(Base):
    """One row of the 'Goals by Period' tabs (all / H / V)."""

    __tablename__ = "team_period_stats"
    season_id: Mapped[str] = mapped_column(String, primary_key=True)
    split: Mapped[str] = mapped_column(String, primary_key=True)
    team_id: Mapped[int] = mapped_column(ForeignKey("team.id"), primary_key=True)
    gp: Mapped[int] = mapped_column(Integer)
    w: Mapped[int] = mapped_column(Integer)
    l: Mapped[int] = mapped_column(Integer)  # noqa: E741
    ot: Mapped[int] = mapped_column(Integer)
    pts: Mapped[int] = mapped_column(Integer)
    pts_pct: Mapped[float] = mapped_column(Float)
    ev_gf: Mapped[int] = mapped_column(Integer)
    pp_gf: Mapped[int] = mapped_column(Integer)
    sh_gf: Mapped[int] = mapped_column(Integer)
    gf: Mapped[int] = mapped_column(Integer)
    gf_p1: Mapped[int] = mapped_column(Integer)
    gf_p2: Mapped[int] = mapped_column(Integer)
    gf_p3: Mapped[int] = mapped_column(Integer)
    gf_ot: Mapped[int] = mapped_column(Integer)
    ga: Mapped[int] = mapped_column(Integer)
    ga_p1: Mapped[int] = mapped_column(Integer)
    ga_p2: Mapped[int] = mapped_column(Integer)
    ga_p3: Mapped[int] = mapped_column(Integer)
    ga_ot: Mapped[int] = mapped_column(Integer)
    fetched_at: Mapped[datetime] = mapped_column(DateTime)
    source_url: Mapped[str] = mapped_column(String)

    @property
    def avg_gf_p1(self) -> float | None:
        return self.gf_p1 / self.gp if self.gp else None

    @property
    def avg_ga_p1(self) -> float | None:
        return self.ga_p1 / self.gp if self.gp else None
