"""1st-period over/under records computed from NHL game lines (replaces scraping evanalytics).

A game goes OVER when 1P goals (both teams) exceed the line (default 1.5), UNDER when below,
PUSH when equal (only possible with whole-number lines). On 2026-12-09 this reproduced
evanalytics' 1P-total records exactly for every split checked (Anaheim 22-10 all, 12-4 home, 10-6 road).
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from nhl.models.ou_record import OuRecord
from nhl.models.team_game import TeamGame

SPLIT_HR = {"all": None, "home": "H", "road": "R"}


def season_label(season_id: str) -> str:
    return f"{season_id[:4]}-{season_id[6:8]}"


def compute_ou_records(session: Session, season_id: str, line: float = 1.5) -> dict[str, int]:
    games = list(session.scalars(select(TeamGame).where(TeamGame.season_id == season_id)))
    label = season_label(season_id)
    now = datetime.now()
    out = {}
    for split, hr in SPLIT_HR.items():
        tally: dict[int, list[int]] = {}
        for g in games:
            if hr and g.home_road != hr:
                continue
            total = g.gf_p1 + g.ga_p1
            t = tally.setdefault(g.team_id, [0, 0, 0])
            t[0 if total > line else 1 if total < line else 2] += 1
        session.execute(delete(OuRecord).where(OuRecord.season == label, OuRecord.split == split))
        for team_id, (o, u, p) in tally.items():
            session.add(OuRecord(season=label, season_type="Season", split=split, team_id=team_id,
                                 overs=o, unders=u, pushes=p, over_units=None, under_units=None,
                                 over_roi=None, under_roi=None, fetched_at=now,
                                 source_url=f"computed from nhl.com game lines, 1P line {line}"))
        out[split] = len(tally)
    session.flush()
    return out
