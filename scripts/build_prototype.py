"""Build a self-contained, interactive prototype of the Summary dashboard from the workbook data.

Usage: python scripts/build_prototype.py [out.html] [--results]
Loads every workbook tab into an in-memory DB, exports each day's summary from
2025-03-01 to 2025-04-17 plus every other tab, and embeds it all in the dashboard page
(which then runs without a server; edits are kept in the browser's local storage).
--results fetches the 2024-25 nhl.com game lines (needs network) so the plays tracker can be
back-tested: every OVER 1.5 signal in the range is recorded and settled.
"""

from __future__ import annotations

import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

from nhl.db import init_db, make_engine, session_factory
from nhl.summary.export import export_range
from nhl.workbook import import_all

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "src" / "nhl" / "web" / "static" / "summary.html"
SNAPSHOT = "2025-03-20"  # date of the workbook's data
P1_DATE = "2025-03-11"  # date of the workbook's 1st-period odds
SOURCE_DATES = {"Schedule": SNAPSHOT, "Goals by period": SNAPSHOT, "1P over/under": SNAPSHOT}


def main(out: Path, fetch_results: bool = False) -> None:
    engine = make_engine("sqlite:///:memory:")
    init_db(engine)
    s = session_factory(engine)()
    import_all(s, "20242025")
    start, end = date(2025, 3, 1), date(2025, 4, 17)
    from nhl.plays.service import record_plays, settle

    results = ""
    if fetch_results:
        from nhl.ingest.nhl_api import fetch_team_games

        results = f", {fetch_team_games(s, '20242025')} team-games"
    d = start
    while d <= end:
        record_plays(s, d)
        d += timedelta(days=1)
    results += f", {settle(s)} plays settled"
    s.commit()
    days = export_range(s, start, end)
    for d, day in days.items():
        for fr in day["fresh"]:
            # the workbook has no fetch times: stamp each source with the date its data is from
            if fr["name"] in SOURCE_DATES:
                fr["at"] = SOURCE_DATES[fr["name"]] + "T00:00"
            elif fr["at"]:
                fr["at"] = (P1_DATE if fr["name"] == "1P odds" else d) + "T00:00"
            fr["stale"] = False
    keys = sorted(days)
    emb = {"today": SNAPSHOT, "p1date": P1_DATE, "first": keys[0], "last": keys[-1], "days": days,
           "tabs": export_tabs(s, start, end)}
    payload = json.dumps(emb, separators=(",", ":")).replace("</", "<\\/")
    html = PAGE.read_text(encoding="utf-8")
    marker = '<script type="application/json" id="embedded">null</script>'
    assert marker in html
    out.write_text(html.replace(marker, f'<script type="application/json" id="embedded">{payload}</script>'),
                   encoding="utf-8")
    print(f"Wrote {out} ({out.stat().st_size // 1024} KB, {len(days)} days{results})")


def export_tabs(s, start: date, end: date) -> dict:
    from sqlalchemy import select

    from nhl.models.odds import OddsSnapshot
    from nhl.web import tabs

    season = "20242025"
    snap = date.fromisoformat(SNAPSHOT)
    out = {"matchups": tabs.matchups(s, snap), "teams": tabs.teams_tab(s), "plays": tabs.plays(s)}
    for split in tabs.SPLITS:
        out[f"goals|{split}"] = tabs.goals(s, season, split)
        out[f"ou|{split}"] = tabs.ou(s, season, split)
    for d, market in {(x.odds_date, x.market) for x in s.scalars(select(OddsSnapshot))}:
        out[f"odds|{d.isoformat()}|{market}"] = tabs.odds(s, d, market)
    d = start - timedelta(days=start.weekday())
    while d <= end:
        out[f"schedule|{d.isoformat()}"] = tabs.schedule(s, d)
        d += timedelta(days=7)
    # the workbook has no fetch times: say where the data is from instead of the import time
    for v in out.values():
        v["sub"] = re.sub(r" Fetched [^.]*\.", f" From the workbook, as of {SNAPSHOT}.", v.get("sub", ""))
        v["sub"] = re.sub(r"captured \d{4}-\d\d-\d\d \d\d:\d\d", "from the workbook", v["sub"])
        for h in v.get("history", []):
            h["at"] = "workbook"
    return out


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(Path(args[0]) if args else ROOT / "dist" / "prototype.html", fetch_results="--results" in sys.argv)
