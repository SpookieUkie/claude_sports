"""Daily Update and Refresh Odds (TASK-007-06): run every live fetcher, each isolated.

A failing source is rolled back and reported; the data already stored for it stays.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, timedelta

from sqlalchemy.orm import Session

from nhl.config import load_settings


@dataclass
class StepResult:
    source: str
    ok: bool
    message: str


def _schedule(s: Session) -> str:
    from nhl.ingest.nhl_api import fetch_schedule

    n = fetch_schedule(s, date.today() - timedelta(days=1), days=8)
    return f"{n} games (yesterday to next week)"


def _goals(s: Session) -> str:
    from nhl.ingest.nhl_api import fetch_goals_by_period

    season = load_settings().season_id
    counts = {split: fetch_goals_by_period(s, season, split) for split in ("all", "home", "road")}
    return ", ".join(f"{k} {v}" for k, v in counts.items()) + " teams"


def _ou(s: Session) -> str:
    from nhl.ingest.nhl_api import fetch_team_games
    from nhl.stats.ou_compute import compute_ou_records

    settings = load_settings()
    n = fetch_team_games(s, settings.season_id)
    compute_ou_records(s, settings.season_id, settings.p1_total_line)
    return f"{n} team-games, records at 1P line {settings.p1_total_line}"


def _form(s: Session) -> str:
    from nhl.ingest.covers import fetch_form

    d, n = fetch_form(s, load_settings().season_id)
    return f"{n} teams for {d.isoformat()}"


def _odds(s: Session) -> str:
    from nhl.ingest.centsports import fetch_odds

    return "; ".join(fetch_odds(s, "game") + fetch_odds(s, "p1"))


def _settle(s: Session) -> str:
    from nhl.plays.service import record_and_settle

    return record_and_settle(s)


# Order per REQ-007-10.
FETCHERS: dict[str, Callable[[Session], str]] = {
    "Schedule": _schedule,
    "Goals by period": _goals,
    "1P over/under": _ou,
    "Form": _form,
    "Odds": _odds,
    "Plays": _settle,
}


def _run(session: Session, names: list[str]) -> list[StepResult]:
    results = []
    for name in names:
        try:
            msg = FETCHERS[name](session)
            session.commit()
            results.append(StepResult(name, True, msg))
        except Exception as exc:  # noqa: BLE001  (each source isolated: a failure keeps old data)
            session.rollback()
            results.append(StepResult(name, False, str(exc) or exc.__class__.__name__))
    return results


def daily_update(session: Session) -> list[StepResult]:
    return _run(session, list(FETCHERS))


def refresh_odds(session: Session) -> list[StepResult]:
    return _run(session, ["Odds", "Plays"])
