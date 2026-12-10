"""Every team name used anywhere in the workbook resolves (TASK-001-03)."""

import csv
import re

from nhl.config import CSV_DIR
from nhl.teams.resolver import resolve


def _col(fn, idx, start=1):
    rows = list(csv.reader((CSV_DIR / fn).open(encoding="utf-8")))[start:]
    return [r[idx] for r in rows if len(r) > idx and r[idx].strip()]


def test_all_resolve(seeded):
    names = []
    for fn in ("Goals_by_Period.csv", "Goals_by_Period_H.csv", "Goals_by_Period_V.csv"):
        names += [("nhl_stats", n) for n in _col(fn, 1)]
    for fn in ("ATS_1st_P.csv", "H_ATS_1P.csv", "V_ATS_1P.csv"):
        names += [("evanalytics", n) for n in _col(fn, 2)]
    for row in list(csv.reader((CSV_DIR / "Schedule.csv").open(encoding="utf-8")))[2:]:
        if row[0] >= "2024-10-01":
            names += [("schedule", row[1]), ("schedule", row[2])]
    for fn in ("Odds.csv", "Odds_1P.csv"):
        names += [("centsports", n) for n in _col(fn, 0, 4) if not re.search(r"\d|SPREAD|#REF", n)]
    names += [("covers", n) for n in _col("NHL_Matchups.csv", 1, 3)[:28]]
    failed = sorted({(s, n) for s, n in names if resolve(seeded, s, n) is None})
    assert failed == []
