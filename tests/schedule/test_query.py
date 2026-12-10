import json
from datetime import date

from nhl.config import SOURCE_DIR
from nhl.schedule.query import games_on


def test_matches_fixture_order(loaded):
    fx = json.loads((SOURCE_DIR / "summary_2025-03-20_expected.json").read_text())
    expected = [(g["visitor"]["Game"], g["home"]["Game"]) for g in fx["games"]]
    got = [(g.visitor.full_name, g.home.full_name) for g in games_on(loaded, date(2025, 3, 20))]
    assert got == expected


def test_empty_date(loaded):
    assert games_on(loaded, date(2025, 7, 1)) == []
