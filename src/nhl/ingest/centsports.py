"""centsports.com odds pages -> odds snapshots (TASK-006-03). Verified layout 2026-12-09: one <table> per
game; <thead> holds <time datetime="UTC ISO">; each <tbody> team row has name (<small>place</small>common),
spread '+1.5 (-170)', moneyline '+136' (or '-' when none), total 'O 6.5 (-135)'."""

from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime

from bs4 import BeautifulSoup
from sqlalchemy.orm import Session

from nhl.ingest.http import FetchError, GetText, get_text
from nhl.ingest.nhl_api import ET, utc_to_et_date
from nhl.odds.importer import store_snapshot
from nhl.odds.parser import ML_RE, ParsedLine, parse_line_price

URLS = {"game": "https://www.centsports.com/nhl/picks/full-game",
        "p1": "https://www.centsports.com/nhl/picks/first-period"}


def parse_page(html: str) -> dict[date, list[ParsedLine]]:
    soup = BeautifulSoup(html, "html.parser")
    out: dict[date, list[ParsedLine]] = defaultdict(list)
    for table in soup.find_all("table"):
        t = table.find("time")
        if t is None or not t.get("datetime"):
            continue
        d = utc_to_et_date(t["datetime"])
        kick = datetime.fromisoformat(t["datetime"].replace("Z", "+00:00")).astimezone(ET)
        start_text = kick.strftime("%-I:%M %p ET")
        body = table.find("tbody") or table
        for tr in body.find_all("tr", recursive=False):
            tds = tr.find_all("td", recursive=False)
            if len(tds) < 4:
                continue
            name = " ".join(tds[0].stripped_strings)
            spread_l, spread_p = parse_line_price(" ".join(tds[1].stripped_strings))
            ml_text = " ".join(tds[2].stripped_strings)
            total_l, total_p = parse_line_price(" ".join(tds[3].stripped_strings))
            ml = int(ml_text) if ML_RE.match(ml_text) else None
            if spread_l is None and ml is None and total_l is None:
                continue
            out[d].append(ParsedLine(name, start_text, spread_l, spread_p, ml, total_l, total_p))
    return out


def fetch_odds(session: Session, market: str, get: GetText = get_text) -> list[str]:
    by_date = parse_page(get(URLS[market]))
    if not by_date:
        raise FetchError(f"no odds found on centsports {market} page")
    now = datetime.now()
    report = []
    for d, lines in sorted(by_date.items()):
        snap, unmatched = store_snapshot(session, d, market, lines, URLS[market], fetched_at=now)
        report.append(f"{market} {d}: {len(snap.lines)} lines" + (f" (no game for {', '.join(unmatched)})"
                                                                   if unmatched else ""))
    return report
