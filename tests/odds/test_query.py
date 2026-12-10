import json
from datetime import date, datetime, timedelta

from nhl.config import SOURCE_DIR
from nhl.odds.query import market_status, odds_for_game
from nhl.schedule.query import games_on

D = date(2025, 3, 20)


def _blank(v):
    return None if v in ("", None) else v


def test_game_odds_match_fixture(loaded):
    fx = json.loads((SOURCE_DIR / "summary_2025-03-20_expected.json").read_text())
    for game, exp in zip(games_on(loaded, D), fx["games"]):
        o = odds_for_game(loaded, D, game)
        assert o[game.visitor_id].game_ml == _blank(exp["visitor"]["Game m/l"])
        assert o[game.home_id].game_ml == _blank(exp["home"]["Game m/l"])
        tot = _blank(exp["visitor"]["Game O-U"])
        assert o[game.visitor_id].game_total == (float(tot) if tot is not None else None)


def test_no_cross_date(loaded):
    for game in games_on(loaded, D):
        o = odds_for_game(loaded, D, game)
        assert all(x.p1_ml is None and x.p1_total == "" for x in o.values())
    status = {m.market: m for m in market_status(loaded, D, 6)}
    assert status["p1"].missing and not status["game"].missing


def test_p1_formatting(loaded):
    g = games_on(loaded, date(2025, 3, 11))[0]
    o = odds_for_game(loaded, date(2025, 3, 11), g)
    assert any(x.p1_spread.startswith(("+0.5 (", "-0.5 (")) for x in o.values())


def test_stale_flag(loaded):
    later = datetime.now() + timedelta(hours=7)
    status = {m.market: m for m in market_status(loaded, D, 6, now=later)}
    assert status["game"].stale
