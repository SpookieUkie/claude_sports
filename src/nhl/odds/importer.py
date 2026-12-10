"""Import the workbook's Odds and Odds 1P tabs as snapshots (TASK-006-02)."""

from __future__ import annotations

from datetime import date, datetime
from pathlib import Path

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from nhl.config import CSV_DIR
from nhl.csvutil import read_rows
from nhl.models.game import Game
from nhl.models.odds import OddsLine, OddsSnapshot
from nhl.odds.parser import ParsedLine, parse_odds_rows
from nhl.teams.resolver import resolve

FILES = {"game": "Odds.csv", "p1": "Odds_1P.csv"}


def store_snapshot(session: Session, odds_date: date, market: str, lines: list[ParsedLine],
                   source_url: str, fetched_at: datetime | None = None) -> tuple[OddsSnapshot, list[str]]:
    snap = OddsSnapshot(odds_date=odds_date, market=market, fetched_at=fetched_at or datetime.now(),
                        source_url=source_url)
    session.add(snap)
    unmatched: list[str] = []
    for p in lines:
        team = resolve(session, "centsports", p.team)
        if team is None:
            unmatched.append(p.team)
            continue
        game = session.scalar(select(Game).where(
            Game.game_date == odds_date, or_(Game.visitor_id == team.id, Game.home_id == team.id)))
        if game is None:
            unmatched.append(p.team)
        snap.lines.append(OddsLine(
            team_id=team.id, game_id=game.id if game else None, start_time_text=p.start_time_text,
            spread_line=p.spread_line, spread_price=p.spread_price, moneyline=p.moneyline,
            total_line=p.total_line, total_price=p.total_price))
    session.flush()
    return snap, unmatched


def import_odds(session: Session, csv_dir: Path | None = None) -> list[str]:
    report = []
    for market, fn in FILES.items():
        rows = read_rows((csv_dir or CSV_DIR) / fn)
        source_url = rows[0][0]
        odds_date = datetime.fromisoformat(rows[1][0]).date()
        snap, unmatched = store_snapshot(session, odds_date, market, parse_odds_rows(rows[3:]), source_url)
        report.append(f"{market}: {len(snap.lines)} lines for {odds_date}"
                      + (f"; unmatched: {', '.join(unmatched)}" if unmatched else ""))
    session.commit()
    return report
