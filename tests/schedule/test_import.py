from datetime import date

from sqlalchemy import func, select

from nhl.models.game import Game
from nhl.models.team import UnresolvedName
from nhl.schedule.importer import import_schedule


def test_count_2025_03_20(loaded):
    assert loaded.scalar(select(func.count(Game.id)).where(Game.game_date == date(2025, 3, 20))) == 14


def test_idempotent(seeded):
    n1 = import_schedule(seeded, "20242025")
    total = seeded.scalar(select(func.count(Game.id)))
    import_schedule(seeded, "20242025")
    assert seeded.scalar(select(func.count(Game.id))) == total
    assert n1 >= total
    assert seeded.scalar(select(func.count(UnresolvedName.id))) == 0
