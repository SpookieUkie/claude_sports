"""Import the workbook's Schedule tab (TASK-002-01)."""

from __future__ import annotations

from datetime import date, datetime, time
from pathlib import Path

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from nhl.config import CSV_DIR
from nhl.csvutil import read_rows
from nhl.models.game import Game
from nhl.teams.resolver import resolve


def upsert_game(session: Session, season_id: str, d: date, t: time | None, visitor_id: int, home_id: int,
                seq: int | None = None, source_game_id: str | None = None) -> Game:
    game = session.scalar(
        select(Game).where(Game.game_date == d, Game.visitor_id == visitor_id, Game.home_id == home_id)
    )
    now = datetime.now()
    if game is None:
        if seq is None:
            seq = (session.scalar(select(func.max(Game.import_seq))) or 0) + 1
        game = Game(season_id=season_id, game_date=d, start_time=t, visitor_id=visitor_id, home_id=home_id,
                    import_seq=seq, source_game_id=source_game_id, updated_at=now)
        session.add(game)
    else:
        if t is not None and game.start_time != t:
            game.start_time = t
            game.updated_at = now
        if source_game_id:
            game.source_game_id = source_game_id
    return game


def import_schedule(session: Session, season_id: str, csv_path: Path | None = None) -> int:
    rows = read_rows(csv_path or CSV_DIR / "Schedule.csv")
    count = 0
    for i, row in enumerate(rows[2:], start=3):
        if len(row) < 3 or not row[0] or not row[1] or not row[2]:
            continue
        d = datetime.fromisoformat(row[0]).date()
        t = time.fromisoformat(row[3]) if len(row) > 3 and row[3] else None
        v = resolve(session, "schedule", row[1])
        h = resolve(session, "schedule", row[2])
        if v is None or h is None:
            continue
        upsert_game(session, season_id, d, t, v.id, h.id, seq=i)
        count += 1
    session.commit()
    return count
