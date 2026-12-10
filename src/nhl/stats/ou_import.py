"""Import the 1st-period over/under ('ATS') tabs (TASK-004-01)."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from sqlalchemy.orm import Session

from nhl.config import CSV_DIR
from nhl.csvutil import intval, num, read_rows
from nhl.models.ou_record import OuRecord
from nhl.teams.resolver import resolve

FILES = {"all": "ATS_1st_P.csv", "home": "H_ATS_1P.csv", "road": "V_ATS_1P.csv"}
SOURCE_URL = "https://evanalytics.com/nhl/stats/1p-total"


def import_ou_records(session: Session, csv_dir: Path | None = None) -> dict[str, int]:
    out = {}
    now = datetime.now()
    for split, fn in FILES.items():
        rows = read_rows((csv_dir or CSV_DIR) / fn)
        n = 0
        for row in rows[1:]:
            if len(row) < 10 or not row[2].strip():
                continue
            team = resolve(session, "evanalytics", row[2])
            if team is None:
                continue
            session.merge(OuRecord(
                season=row[0], season_type=row[1], split=split, team_id=team.id,
                overs=intval(row[3]) or 0, unders=intval(row[4]) or 0, pushes=intval(row[5]) or 0,
                over_units=num(row[6]) or 0.0, under_units=num(row[7]) or 0.0,
                over_roi=num(row[8]) or 0.0, under_roi=num(row[9]) or 0.0,
                fetched_at=now, source_url=SOURCE_URL,
            ))
            n += 1
        out[split] = n
    session.commit()
    return out
