from sqlalchemy import select

from nhl.models.period_stats import TeamPeriodStats
from nhl.models.team import Team


def test_dallas_road(loaded):
    dal = loaded.scalar(select(Team).where(Team.full_name == "Dallas Stars"))
    r = loaded.get(TeamPeriodStats, ("20242025", "road", dal.id))
    assert (r.avg_gf_p1, r.avg_ga_p1) == (36 / 32, 28 / 32) == (1.125, 0.875)


def test_zero_gp():
    r = TeamPeriodStats(gp=0, gf_p1=3, ga_p1=2)
    assert r.avg_gf_p1 is None and r.avg_ga_p1 is None
