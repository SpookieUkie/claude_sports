from sqlalchemy import func, select

from nhl.models.ou_record import OuRecord
from nhl.models.team import Team


def _rec(s, name, split):
    t = s.scalar(select(Team).where(Team.full_name == name))
    return s.scalar(select(OuRecord).where(OuRecord.team_id == t.id, OuRecord.split == split))


def test_counts(loaded):
    for split in ("all", "home", "road"):
        assert loaded.scalar(select(func.count()).select_from(OuRecord).where(OuRecord.split == split)) == 32


def test_values(loaded):
    a = _rec(loaded, "Anaheim Ducks", "all")
    assert (a.overs, a.unders, a.pushes, a.over_units, a.over_roi) == (38, 30, 0, -3.1, -0.0332)
    b = _rec(loaded, "Boston Bruins", "home")
    assert (b.overs, b.unders, b.pushes) == (19, 15, 0)
