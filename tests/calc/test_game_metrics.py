from nhl.calc.summary import TeamInputs, game_metrics, team_metrics

COL = TeamInputs(gp=69, gf=228, ga=197, gf_p1=59, ga_p1=67, overs=34)
OTT = TeamInputs(gp=67, gf=197, ga=191, gf_p1=57, ga_p1=51, overs=29)


def test_col_ott():
    g = game_metrics(team_metrics(COL), team_metrics(OTT))
    assert (round(g.pct_chance_over, 3), round(g.proj_total_p1, 3), round(g.proj_total_game, 3)) == (0.463, 1.721, 5.978)
    assert g.play == ""


def _with_pct(p):
    return team_metrics(TeamInputs(gp=100, overs=p * 100))


def test_signal_threshold():
    assert game_metrics(_with_pct(0.6), _with_pct(0.568)).play == "OVER 1.5"
    assert game_metrics(_with_pct(0.58), _with_pct(0.58)).play == ""  # strictly greater
    assert game_metrics(_with_pct(0.6), _with_pct(0.6), threshold=0.65).play == ""


def test_average_semantics():
    g = game_metrics(team_metrics(TeamInputs()), _with_pct(0.433))
    assert round(g.pct_chance_over, 3) == 0.433
    assert g.proj_total_p1 is None
