"""Build a self-contained, interactive prototype of the Summary dashboard from the workbook data.

Usage: python scripts/build_prototype.py [out.html]
Loads every workbook tab into an in-memory DB, exports each day's summary from
2025-03-01 to 2025-04-17 and embeds it in the dashboard page (which then runs without a server).
"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

from nhl.db import init_db, make_engine, session_factory
from nhl.summary.export import export_range
from nhl.workbook import import_all

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "src" / "nhl" / "web" / "static" / "summary.html"
SNAPSHOT = "2025-03-20"  # date of the workbook's data
P1_DATE = "2025-03-11"  # date of the workbook's 1st-period odds
SOURCE_DATES = {"Schedule": SNAPSHOT, "Goals by period": SNAPSHOT, "1P over/under": SNAPSHOT}


def main(out: Path) -> None:
    engine = make_engine("sqlite:///:memory:")
    init_db(engine)
    s = session_factory(engine)()
    import_all(s, "20242025")
    days = export_range(s, date(2025, 3, 1), date(2025, 4, 17))
    for d, day in days.items():
        for fr in day["fresh"]:
            # the workbook has no fetch times: stamp each source with the date its data is from
            if fr["name"] in SOURCE_DATES:
                fr["at"] = SOURCE_DATES[fr["name"]] + "T00:00"
            elif fr["at"]:
                fr["at"] = (P1_DATE if fr["name"] == "1P odds" else d) + "T00:00"
            fr["stale"] = False
    keys = sorted(days)
    emb = {"today": SNAPSHOT, "p1date": P1_DATE, "first": keys[0], "last": keys[-1], "days": days}
    payload = json.dumps(emb, separators=(",", ":")).replace("</", "<\\/")
    html = PAGE.read_text(encoding="utf-8")
    marker = '<script type="application/json" id="embedded">null</script>'
    assert marker in html
    out.write_text(html.replace(marker, f'<script type="application/json" id="embedded">{payload}</script>'),
                   encoding="utf-8")
    print(f"Wrote {out} ({out.stat().st_size // 1024} KB, {len(days)} days)")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dist" / "prototype.html")
