"""Games on a date (TASK-002-02)."""

from __future__ import annotations

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from nhl.models.game import Game


def games_on(session: Session, d: date) -> list[Game]:
    games = list(session.scalars(select(Game).where(Game.game_date == d)))
    return sorted(games, key=lambda g: (g.start_time is None, g.start_time or 0, g.import_seq))
