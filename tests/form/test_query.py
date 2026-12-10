from datetime import date

from sqlalchemy import select

from nhl.form.query import form_for
from nhl.models.team import Team


def _id(s, n):
    return s.scalar(select(Team.id).where(Team.full_name == n))


def test_colorado(loaded):
    f = form_for(loaded, date(2025, 3, 20), _id(loaded, "Colorado Avalanche"))
    assert (f.season_gfa, f.season_gaa, f.streak_su, f.streak_ou) == (3.3, 2.86, "L1", "U1")


def test_missing(loaded):
    assert form_for(loaded, date(2025, 3, 20), _id(loaded, "Detroit Red Wings")) is None
