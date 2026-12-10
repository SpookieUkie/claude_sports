from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from nhl.db import Base


class OuRecord(Base):
    """1st-period total over/under record (the 'ATS' tabs)."""

    __tablename__ = "team_1p_total_record"
    season: Mapped[str] = mapped_column(String, primary_key=True)  # e.g. "2024-25"
    season_type: Mapped[str] = mapped_column(String, primary_key=True)
    split: Mapped[str] = mapped_column(String, primary_key=True)
    team_id: Mapped[int] = mapped_column(ForeignKey("team.id"), primary_key=True)
    overs: Mapped[int] = mapped_column(Integer)
    unders: Mapped[int] = mapped_column(Integer)
    pushes: Mapped[int] = mapped_column(Integer)
    over_units: Mapped[float | None] = mapped_column(Float)
    under_units: Mapped[float | None] = mapped_column(Float)
    over_roi: Mapped[float | None] = mapped_column(Float)
    under_roi: Mapped[float | None] = mapped_column(Float)
    fetched_at: Mapped[datetime] = mapped_column(DateTime)
    source_url: Mapped[str] = mapped_column(String)
