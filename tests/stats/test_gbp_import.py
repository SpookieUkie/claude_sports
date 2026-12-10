from sqlalchemy import func, select

from nhl.models.period_stats import TeamPeriodStats
from nhl.models.team import Team


def _team(s, name):
    return s.scalar(select(Team).where(Team.full_name == name))


def test_counts(loaded):
    for split in ("all", "home", "road"):
        n = loaded.scalar(select(func.count()).select_from(TeamPeriodStats).where(TeamPeriodStats.split == split))
        assert n == 32


def test_buffalo_values(loaded):
    r = loaded.get(TeamPeriodStats, ("20242025", "all", _team(loaded, "Buffalo Sabres").id))
    assert (r.gp, r.gf, r.gf_p1, r.ga_p1) == (66, 206, 75, 57)


def test_montreal_resolves(loaded):
    assert loaded.get(TeamPeriodStats, ("20242025", "all", _team(loaded, "Montreal Canadiens").id)) is not None
