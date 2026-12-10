from datetime import date

from sqlalchemy import func, select

from nhl.form.importer import banner_date
from nhl.models.team import Team
from nhl.models.team_form import TeamForm

D = date(2025, 3, 20)


def test_banner_date():
    assert banner_date("Thursday, Mar 20 For all the latest", "20242025") == D
    assert banner_date("Saturday, Oct 12", "20242025") == date(2024, 10, 12)


def test_edm(loaded):
    edm = loaded.scalar(select(Team).where(Team.full_name == "Edmonton Oilers"))
    f = loaded.get(TeamForm, (D, edm.id))
    assert (f.season_w, f.season_l, f.season_ol, f.season_sl) == (40, 24, 3, 1)
    assert (f.season_gfa, f.season_gaa, f.streak_su, f.streak_ou) == (3.25, 2.85, "W3", "O1")


def test_all_resolve(loaded):
    assert loaded.scalar(select(func.count()).select_from(TeamForm).where(TeamForm.form_date == D)) == 28
