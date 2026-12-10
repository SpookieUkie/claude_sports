"""Plays tracker: record each OVER 1.5 signal on its day and settle it from NHL game lines.

Fills the workbook's empty 'Total Unit Profit/Loss' cell. Assumptions (docs/product/ASSUMPTIONS.md):
1 unit per play, priced at the captured 1P total 'O 1.5' price when available, otherwise -110.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from nhl.models.game import Game
from nhl.models.odds import OddsLine
from nhl.models.play import Play
from nhl.models.team_game import TeamGame
from nhl.odds.query import latest_snapshot
from nhl.summary.service import build_summary

DEFAULT_PRICE = -110


def payout(price: int | None, stake: float) -> float:
    p = price if price is not None else DEFAULT_PRICE
    return stake * (p / 100 if p > 0 else 100 / abs(p))


def _over_price(session: Session, d: date, game: Game) -> int | None:
    snap = latest_snapshot(session, d, "p1")
    if snap is None:
        return None
    for line in session.scalars(select(OddsLine).where(OddsLine.snapshot_id == snap.id,
                                                       OddsLine.team_id == game.visitor_id)):
        # centsports lists the over on the visitor row ('O 1.5 (-166)')
        if line.total_line == 1.5:
            return line.total_price
    return None


def record_plays(session: Session, d: date) -> int:
    """Record today's signals (idempotent; an existing play keeps its original numbers)."""
    s = build_summary(session, d)
    n = 0
    for gv in s.games:
        if not gv.calc.play:
            continue
        if session.scalar(select(Play).where(Play.game_id == gv.game_id)):
            continue
        game = session.get(Game, gv.game_id)
        session.add(Play(game_id=gv.game_id, game_date=d, pct=gv.calc.pct_chance_over, threshold=s.threshold,
                         line=1.5, price=_over_price(session, d, game), recorded_at=datetime.now()))
        n += 1
    session.flush()
    return n


def settle(session: Session) -> int:
    n = 0
    for play in session.scalars(select(Play).where(Play.status == "pending")):
        game = session.get(Game, play.game_id)
        tg = session.scalar(select(TeamGame).where(TeamGame.game_date == play.game_date,
                                                   TeamGame.team_id == game.home_id))
        if tg is None:
            continue
        goals = tg.gf_p1 + tg.ga_p1
        play.p1_goals = goals
        play.status = "won" if goals > play.line else "lost" if goals < play.line else "push"
        play.units = (payout(play.price, play.stake) if play.status == "won"
                      else -play.stake if play.status == "lost" else 0.0)
        play.settled_at = datetime.now()
        n += 1
    session.flush()
    return n


def record_and_settle(session: Session, today: date | None = None) -> str:
    today = today or date.today()
    recorded = sum(record_plays(session, d) for d in (today - timedelta(days=1), today))
    settled = settle(session)
    return f"{recorded} new plays recorded, {settled} settled"


def totals(session: Session) -> dict:
    plays = list(session.scalars(select(Play).where(Play.taken)))
    done = [p for p in plays if p.status != "pending"]
    return {"plays": len(plays), "settled": len(done), "won": sum(p.status == "won" for p in done),
            "lost": sum(p.status == "lost" for p in done), "units": round(sum(p.units or 0 for p in done), 2)}
