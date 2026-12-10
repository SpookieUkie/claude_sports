"""Import the NHL Matchups (covers.com printsheet) tab (TASK-005-01)."""

from __future__ import annotations

import re
from datetime import date, datetime
from pathlib import Path

from sqlalchemy.orm import Session

from nhl.config import CSV_DIR
from nhl.csvutil import intval, num, read_rows
from nhl.models.team_form import TeamForm
from nhl.teams.resolver import resolve

MONTHS = {m: i for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], start=1)}


def banner_date(banner: str, season_id: str) -> date:
    """'Thursday, Mar 20 ...' + season 20242025 -> 2025-03-20 (Oct-Dec belong to the first year)."""
    m = re.search(r"\b([A-Z][a-z]{2})[a-z]* (\d{1,2})\b", banner)
    if not m:
        raise ValueError(f"No date in banner: {banner!r}")
    month, day = MONTHS[m.group(1)], int(m.group(2))
    year = int(season_id[:4]) if month >= 9 else int(season_id[4:])
    return date(year, month, day)


def row_to_form(form_date: date, team_id: int, r: list[str], fetched_at: datetime) -> TeamForm:
    return TeamForm(
        form_date=form_date, team_id=team_id,
        season_w=intval(r[2]), season_l=intval(r[3]), season_ol=intval(r[4]), season_sl=intval(r[5]),
        season_gfa=num(r[6]), season_gaa=num(r[7]), pp_pct=num(r[8]), pk_pct=num(r[9]),
        ha_w=intval(r[10]), ha_l=intval(r[11]), ha_ol=intval(r[12]), ha_sl=intval(r[13]),
        ha_gfa=num(r[14]), ha_gaa=num(r[15]),
        l5_w=intval(r[16]), l5_l=intval(r[17]), l5_ol=intval(r[18]), l5_sl=intval(r[19]),
        l5_gfa=num(r[20]), l5_gaa=num(r[21]),
        streak_su=(r[22] or None), streak_ou=(r[23] or None), fetched_at=fetched_at,
    )


def import_form(session: Session, season_id: str, csv_path: Path | None = None) -> tuple[date, int]:
    rows = read_rows(csv_path or CSV_DIR / "NHL_Matchups.csv")
    form_date = banner_date(rows[0][0], season_id)
    now = datetime.now()
    n = 0
    for r in rows[3:]:
        if len(r) < 24 or not r[1].strip() or num(r[2]) is None:
            continue
        team = resolve(session, "covers", r[1])
        if team is None:
            continue
        session.merge(row_to_form(form_date, team.id, r, now))
        n += 1
    session.commit()
    return form_date, n
