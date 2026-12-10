import json
from datetime import date

from nhl.config import SOURCE_DIR
from nhl.summary.service import build_summary

D = date(2025, 3, 20)
FX = json.loads((SOURCE_DIR / "summary_2025-03-20_expected.json").read_text())


def test_2025_03_20(loaded):
    s = build_summary(loaded, D, season_id="20242025", threshold=0.58)
    assert len(s.games) == 14
    for gv, exp in zip(s.games, FX["games"]):
        assert gv.visitor.name == exp["visitor"]["Game"]
        if gv.visitor.name == "Montreal Canadiens":
            continue
        assert round(gv.calc.pct_chance_over, 3) == round(exp["visitor"]["% Chance 1P Over"], 3)
        assert round(gv.calc.proj_total_p1, 3) == round(exp["visitor"]["Proj Total 1st P"], 3)
        assert round(gv.calc.proj_total_game, 3) == round(exp["visitor"]["Game Proj Total"], 3)
        assert gv.calc.play == (exp["visitor"]["PLAY?"] or "")
        assert gv.visitor.row.inputs.gfa == exp["visitor"]["GF    per gm"]
        assert gv.home.row.inputs.streak_ou == exp["home"]["Streak O-U"]
    assert s.plays == 1
    p1 = next(m for m in s.markets if m.market == "p1")
    assert p1.missing


def test_missing_markers(loaded):
    s = build_summary(loaded, date(2025, 3, 21), season_id="20242025")
    assert s.games, "schedule has games on 2025-03-21"
    assert all("form (covers)" in gv.visitor.missing for gv in s.games)


def test_empty_date(loaded):
    s = build_summary(loaded, date(2025, 7, 1), season_id="20242025")
    assert s.games == [] and s.plays == 0
