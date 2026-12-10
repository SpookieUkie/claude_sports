import json

from sqlalchemy import select

from nhl.config import SOURCE_DIR
from nhl.models.team import Team
from nhl.stats.ou_pct import pct_over, pct_under

S = "20242025"


def _id(s, name):
    return s.scalar(select(Team.id).where(Team.full_name == name))


def test_matches_fixture(loaded):
    fx = json.loads((SOURCE_DIR / "summary_2025-03-20_expected.json").read_text())
    for g in fx["games"]:
        for row in (g["visitor"], g["home"]):
            if row["Game"] == "Montreal Canadiens":
                continue
            tid = _id(loaded, row["Game"])
            assert round(pct_over(loaded, S, tid), 3) == round(row["% Games 1P OVER"], 3)
            assert round(pct_under(loaded, S, tid), 3) == round(row["% Games 1P UNDER"], 3)
    mtl = _id(loaded, "Montreal Canadiens")
    assert round(pct_over(loaded, S, mtl), 3) == 0.612
    assert round(pct_under(loaded, S, mtl), 3) == 0.388


def test_missing_gp(loaded):
    assert pct_over(loaded, "19992000", _id(loaded, "Colorado Avalanche")) is None
