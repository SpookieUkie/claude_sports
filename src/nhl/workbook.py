"""Load every tab of the workbook into the database (used by `nhl import-workbook` and tests)."""

from __future__ import annotations

from sqlalchemy.orm import Session

from nhl.form.importer import import_form
from nhl.odds.importer import import_odds
from nhl.schedule.importer import import_schedule
from nhl.stats.goals_by_period_import import import_goals_by_period
from nhl.stats.ou_import import import_ou_records
from nhl.teams.seed import seed_teams


WORKBOOK_SEASON = "20242025"


def import_all(session: Session, season_id: str = WORKBOOK_SEASON) -> list[str]:
    """The workbook holds the 2024-25 season; season_id is kept for tests."""
    lines = [f"teams: {seed_teams(session)}"]
    lines.append(f"schedule: {import_schedule(session, season_id)} games")
    lines.append(f"goals by period: {import_goals_by_period(session, season_id)}")
    lines.append(f"1P over/under: {import_ou_records(session)}")
    d, n = import_form(session, season_id)
    lines.append(f"form: {n} teams for {d}")
    lines += [f"odds {x}" for x in import_odds(session)]
    return lines
