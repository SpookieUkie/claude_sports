"""Import the Goals by Period tabs: all, H (home), V (road) (TASK-003-01)."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from sqlalchemy.orm import Session

from nhl.config import CSV_DIR
from nhl.csvutil import intval, num, read_rows
from nhl.models.period_stats import TeamPeriodStats
from nhl.teams.resolver import resolve

FILES = {"all": "Goals_by_Period.csv", "home": "Goals_by_Period_H.csv", "road": "Goals_by_Period_V.csv"}
FIELDS = {
    "GP": "gp", "W": "w", "L": "l", "OT": "ot", "P": "pts", "EV GF": "ev_gf", "PP GF": "pp_gf",
    "SH GF": "sh_gf", "GF": "gf", "GF in P1": "gf_p1", "GF in P2": "gf_p2", "GF in P3": "gf_p3",
    "GF in OT": "gf_ot", "GA": "ga", "GA in P1": "ga_p1", "GA in P2": "ga_p2", "GA in P3": "ga_p3",
    "GA in OT": "ga_ot",
}


def import_goals_by_period(session: Session, season_id: str, csv_dir: Path | None = None) -> dict[str, int]:
    out = {}
    now = datetime.now()
    for split, fn in FILES.items():
        rows = read_rows((csv_dir or CSV_DIR) / fn)
        header = rows[0]
        source_url = next((h for h in header if h.startswith("http")), "workbook")
        n = 0
        for row in rows[1:]:
            if len(row) < 2 or not row[1].strip():
                continue
            team = resolve(session, "nhl_stats", row[1])
            if team is None:
                continue
            rec = dict(zip(header, row))
            values = {attr: intval(rec.get(col)) or 0 for col, attr in FIELDS.items()}
            session.merge(TeamPeriodStats(
                season_id=season_id, split=split, team_id=team.id, pts_pct=num(rec.get("P%")) or 0.0,
                fetched_at=now, source_url=source_url, **values,
            ))
            n += 1
        out[split] = n
    session.commit()
    return out
