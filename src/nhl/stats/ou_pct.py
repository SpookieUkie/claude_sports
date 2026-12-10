"""% games 1P over/under per team, as the workbook computes them (TASK-004-02, BR-1)."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from nhl.models.ou_record import OuRecord
from nhl.models.period_stats import TeamPeriodStats


def _parts(session: Session, season_id: str, team_id: int):
    gp = session.scalar(select(TeamPeriodStats.gp).where(
        TeamPeriodStats.season_id == season_id, TeamPeriodStats.split == "all",
        TeamPeriodStats.team_id == team_id))
    from nhl.stats.ou_compute import season_label

    rec = session.scalar(select(OuRecord).where(OuRecord.split == "all", OuRecord.team_id == team_id,
                                                OuRecord.season == season_label(season_id)))
    return gp, rec


def pct_over(session: Session, season_id: str, team_id: int) -> float | None:
    gp, rec = _parts(session, season_id, team_id)
    return rec.overs / gp if gp and rec else None


def pct_under(session: Session, season_id: str, team_id: int) -> float | None:
    gp, rec = _parts(session, season_id, team_id)
    return rec.unders / gp if gp and rec else None
