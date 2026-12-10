from datetime import date

from sqlalchemy import select

from nhl.models.odds import OddsLine, OddsSnapshot


def test_snapshot_dates(loaded):
    snaps = {s.market: s.odds_date for s in loaded.scalars(select(OddsSnapshot))}
    assert snaps == {"game": date(2025, 3, 20), "p1": date(2025, 3, 11)}


def test_matching(loaded):
    snap = loaded.scalar(select(OddsSnapshot).where(OddsSnapshot.market == "game"))
    lines = list(loaded.scalars(select(OddsLine).where(OddsLine.snapshot_id == snap.id)))
    assert len(lines) >= 26
    assert all(line.game_id is not None for line in lines)
