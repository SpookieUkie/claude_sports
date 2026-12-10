from datetime import date, datetime

from sqlalchemy import select

from nhl.models.game import Game
from nhl.models.team_game import TeamGame
from nhl.plays.service import payout, record_plays, settle, totals

D = date(2025, 3, 20)


def test_payout():
    assert payout(-110, 1) == 100 / 110
    assert payout(150, 1) == 1.5
    assert payout(None, 2) == 2 * 100 / 110


def test_record_and_settle(loaded):
    assert record_plays(loaded, D) == 1  # Philadelphia @ Washington
    assert record_plays(loaded, D) == 0  # idempotent
    game = loaded.scalar(select(Game).where(Game.game_date == D, Game.import_seq.is_not(None))
                         .where(Game.home.has(full_name="Washington Capitals")))
    loaded.add(TeamGame(season_id="20242025", nhl_game_id=1, team_id=game.home_id, game_date=D, home_road="H",
                        opponent_abbrev="PHI", gf=4, ga=2, gf_p1=1, ga_p1=1, fetched_at=datetime.now()))
    assert settle(loaded) == 1
    t = totals(loaded)
    assert (t["won"], t["lost"], t["units"]) == (1, 0, round(100 / 110, 2))
