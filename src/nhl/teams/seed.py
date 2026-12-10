"""Seed the team registry from the workbook's Teams tab (REQ-001-01, REQ-001-02)."""

from __future__ import annotations

import csv
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from nhl.config import CSV_DIR
from nhl.models.team import Team
from nhl.teams.resolver import add_alias

# Teams.csv column index -> alias sources (spec FEAT-001 §Behaviour)
COLUMN_SOURCES: dict[int, tuple[str, ...]] = {
    1: ("schedule", "centsports", "evanalytics", "nhl_stats"),  # B Full Team Name
    2: ("schedule_short",),  # C Schedule Name
    4: ("nhl_stats_short",),  # E NHL.com Name
    5: ("unlabelled_f",),  # F (no header)
    6: ("vegas_insider",),  # G
    7: ("schedule", "centsports", "evanalytics"),  # H Schedule Name 2
    8: ("oddsshark",),  # I
    9: ("covers",),  # J SHORT
}
EXTRA_ALIASES = [("nhl_stats", "Montréal Canadiens", "Montreal Canadiens")]


def seed_teams(session: Session, csv_path: Path | None = None) -> int:
    path = csv_path or CSV_DIR / "Teams.csv"
    rows = list(csv.reader(path.open(encoding="utf-8")))[1:33]
    for row in rows:
        full = row[1].strip()
        team = session.scalar(select(Team).where(Team.full_name == full))
        if team is None:
            team = Team(full_name=full, abbrev=row[9].strip() or None, division=row[3].strip() or None)
            session.add(team)
            session.flush()
        for col, sources in COLUMN_SOURCES.items():
            value = row[col].strip() if col < len(row) else ""
            if value:
                for source in sources:
                    add_alias(session, source, value, team)
    for source, alias, full in EXTRA_ALIASES:
        team = session.scalar(select(Team).where(Team.full_name == full))
        if team:
            add_alias(session, source, alias, team)
    session.commit()
    return len(rows)
