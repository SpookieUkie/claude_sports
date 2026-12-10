"""Odds for a game and market freshness (TASK-006-04)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from nhl.models.game import Game
from nhl.models.odds import MARKETS, OddsLine, OddsSnapshot


def fmt_price(p: int | None) -> str:
    return "" if p is None else (f"+{p}" if p > 0 else str(p))


def fmt_line(line: float | None, price: int | None, signed: bool) -> str:
    """'-0.5 (+163)' for spreads (signed), '1.5 (-115)' for totals."""
    if line is None:
        return ""
    lt = f"{line:+g}" if signed else f"{line:g}"
    return f"{lt} ({fmt_price(price)})"


@dataclass
class TeamOdds:
    game_ml: int | None = None
    game_total: float | None = None
    p1_ml: int | None = None
    p1_spread: str = ""
    p1_total: str = ""


@dataclass
class MarketStatus:
    market: str
    fetched_at: datetime | None
    stale: bool

    @property
    def missing(self) -> bool:
        return self.fetched_at is None


def latest_snapshot(session: Session, d: date, market: str) -> OddsSnapshot | None:
    return session.scalar(select(OddsSnapshot).where(OddsSnapshot.odds_date == d, OddsSnapshot.market == market)
                          .order_by(OddsSnapshot.fetched_at.desc(), OddsSnapshot.id.desc()))


def odds_for_game(session: Session, d: date, game: Game) -> dict[int, TeamOdds]:
    result = {game.visitor_id: TeamOdds(), game.home_id: TeamOdds()}
    for market in MARKETS:
        snap = latest_snapshot(session, d, market)
        if snap is None:
            continue
        for line in session.scalars(select(OddsLine).where(
                OddsLine.snapshot_id == snap.id, OddsLine.team_id.in_(list(result)))):
            o = result[line.team_id]
            if market == "game":
                o.game_ml, o.game_total = line.moneyline, line.total_line
            else:
                o.p1_ml = line.moneyline
                o.p1_spread = fmt_line(line.spread_line, line.spread_price, signed=True)
                o.p1_total = fmt_line(line.total_line, line.total_price, signed=False)
    return result


def market_status(session: Session, d: date, stale_hours: float, now: datetime | None = None) -> list[MarketStatus]:
    now = now or datetime.now()
    out = []
    for market in MARKETS:
        snap = latest_snapshot(session, d, market)
        fetched = snap.fetched_at if snap else None
        stale = bool(fetched and (now - fetched).total_seconds() > stale_hours * 3600)
        out.append(MarketStatus(market, fetched, stale))
    return out
