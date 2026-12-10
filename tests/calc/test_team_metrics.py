from nhl.calc.summary import TeamInputs, team_metrics

COL = TeamInputs(gp=69, gf_p1=59, ga_p1=67, overs=34, unders=35)


def test_colorado():
    r = team_metrics(COL)
    assert [round(x, 3) for x in (r.avg_gf_p1, r.avg_ga_p1, r.pct_over, r.pct_under)] == [0.855, 0.971, 0.493, 0.507]


def test_missing_gp():
    for gp in (None, 0):
        r = team_metrics(TeamInputs(gp=gp, gf_p1=1, ga_p1=1, overs=1, unders=1))
        assert (r.avg_gf_p1, r.avg_ga_p1, r.pct_over, r.pct_under) == (None, None, None, None)
