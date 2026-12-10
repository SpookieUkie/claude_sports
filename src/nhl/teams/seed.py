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
EXTRA_ALIASES = [
    ("nhl_stats", "Montréal Canadiens", "Montreal Canadiens"),
    ("nhl_stats", "Utah Mammoth", "Utah Hockey Club"),
    ("schedule", "Utah Mammoth", "Utah Hockey Club"),
    ("centsports", "Utah Mammoth", "Utah Hockey Club"),
    ("schedule", "Montréal Canadiens", "Montreal Canadiens"),
]

# Official NHL abbreviations (api-web.nhle.com `abbrev`, nhl.com stats `opponentTeamAbbrev`).
NHL_ABBREVS = {
    "Anaheim Ducks": "ANA", "Boston Bruins": "BOS", "Buffalo Sabres": "BUF", "Calgary Flames": "CGY",
    "Carolina Hurricanes": "CAR", "Chicago Blackhawks": "CHI", "Colorado Avalanche": "COL",
    "Columbus Blue Jackets": "CBJ", "Dallas Stars": "DAL", "Detroit Red Wings": "DET", "Edmonton Oilers": "EDM",
    "Florida Panthers": "FLA", "Los Angeles Kings": "LAK", "Minnesota Wild": "MIN", "Montreal Canadiens": "MTL",
    "Nashville Predators": "NSH", "New Jersey Devils": "NJD", "New York Islanders": "NYI",
    "New York Rangers": "NYR", "Ottawa Senators": "OTT", "Philadelphia Flyers": "PHI",
    "Pittsburgh Penguins": "PIT", "San Jose Sharks": "SJS", "Seattle Kraken": "SEA", "St. Louis Blues": "STL",
    "Tampa Bay Lightning": "TBL", "Toronto Maple Leafs": "TOR", "Utah Hockey Club": "UTA",
    "Vancouver Canucks": "VAN", "Vegas Golden Knights": "VGK", "Washington Capitals": "WSH",
    "Winnipeg Jets": "WPG",
}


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
    for full, abbrev in NHL_ABBREVS.items():
        team = session.scalar(select(Team).where(Team.full_name == full))
        if team:
            team.nhl_abbrev = abbrev
            add_alias(session, "nhl_abbrev", abbrev, team)
    for source, alias, full in EXTRA_ALIASES:
        team = session.scalar(select(Team).where(Team.full_name == full))
        if team:
            add_alias(session, source, alias, team)
    session.commit()
    return len(rows)
