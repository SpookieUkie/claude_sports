"""The engine reproduces the workbook's Summary for 2025-03-20 (REQ-007-13)."""

import json

import pytest

from nhl.calc.summary import game_metrics, team_metrics
from nhl.config import SOURCE_DIR

from .workbook_inputs import workbook_inputs

FX = json.loads((SOURCE_DIR / "summary_2025-03-20_expected.json").read_text())

TEAM_COLS = {
    "GP": lambda r: r.inputs.gp, "W": lambda r: r.inputs.w, "L": lambda r: r.inputs.l, "OT": lambda r: r.inputs.ot,
    "GF    per gm": lambda r: r.inputs.gfa, "GA   per gm": lambda r: r.inputs.gaa,
    "PP GF": lambda r: r.inputs.pp_gf, "SH GF": lambda r: r.inputs.sh_gf,
    "GF": lambda r: r.inputs.gf, "GA": lambda r: r.inputs.ga,
    "GF in P1": lambda r: r.inputs.gf_p1, "GA in P1": lambda r: r.inputs.ga_p1,
    "AVG Goals Scored 1P": lambda r: r.avg_gf_p1, "AVG Goals  Allowed 1P": lambda r: r.avg_ga_p1,
    "Away/Home GF P1": lambda r: r.inputs.venue_avg_gf_p1, "Away/Home GA 1P": lambda r: r.inputs.venue_avg_ga_p1,
    "# Games OV 1st P": lambda r: r.inputs.overs, "# Games UN 1st P": lambda r: r.inputs.unders,
    "% Games 1P OVER": lambda r: r.pct_over, "% Games 1P UNDER": lambda r: r.pct_under,
    "Streak SU": lambda r: r.inputs.streak_su, "Streak O-U": lambda r: r.inputs.streak_ou,
}
GAME_COLS = {
    "% Chance 1P Over": lambda g: g.pct_chance_over, "Proj Total 1st P": lambda g: g.proj_total_p1,
    "Game Proj Total": lambda g: g.proj_total_game, "PLAY?": lambda g: g.play or None,
}


def _same(expected, got):
    if expected in ("", None):
        return got in ("", None)
    if isinstance(expected, (int, float)):
        return got is not None and round(float(got), 3) == round(float(expected), 3)
    return expected == got


@pytest.mark.parametrize("game", FX["games"], ids=lambda g: f"{g['visitor']['Game']} @ {g['home']['Game']}")
def test_all_games_match(game):
    """Every game, Montreal included, matches when names are matched the workbook's way."""
    v = team_metrics(workbook_inputs(game["visitor"]["Game"], "visitor"))
    h = team_metrics(workbook_inputs(game["home"]["Game"], "home"))
    g = game_metrics(v, h)
    diffs = []
    for side, row in (("visitor", v), ("home", h)):
        for col, get in TEAM_COLS.items():
            if not _same(game[side][col], get(row)):
                diffs.append((side, col, game[side][col], get(row)))
    for col, get in GAME_COLS.items():
        if not _same(game["visitor"][col], get(g)):
            diffs.append(("game", col, game["visitor"][col], get(g)))
    assert diffs == []


def test_montreal_fixed(loaded):
    """With the team registry (D1 fixed), Montreal's blanks are filled."""
    from datetime import date

    from nhl.summary.service import build_summary

    s = build_summary(loaded, date(2025, 3, 20))
    mtl = next(gr for gr in s.games if gr.visitor.name == "Montreal Canadiens")
    assert mtl.visitor.row.inputs.gp == 67
    assert round(mtl.visitor.row.pct_over, 3) == 0.612
    assert mtl.calc.pct_chance_over is not None and round(mtl.calc.pct_chance_over, 3) == round((41 / 67 + 29 / 67) / 2, 3)
