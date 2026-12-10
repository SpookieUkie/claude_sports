"""Daily Update and Refresh Odds (TASK-007-06, partial).

The action framework is in place; the live fetchers belong to Phase B tasks
(002-03, 003-03, 004-03, 005-02, 006-03), which are blocked on PRODUCT_CONTEXT Q2/Q6.
Until a fetcher is registered, its step reports "not connected" and changes nothing.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from sqlalchemy.orm import Session


@dataclass
class StepResult:
    source: str
    ok: bool
    message: str


class NotConnected(Exception):
    pass


def _not_connected(task: str) -> Callable[[Session], str]:
    def run(session: Session) -> str:
        raise NotConnected(f"live fetcher not built yet ({task})")
    return run


# Order per REQ-007-10. Phase B replaces these with real fetchers.
FETCHERS: dict[str, Callable[[Session], str]] = {
    "Schedule": _not_connected("TASK-002-03"),
    "Goals by period": _not_connected("TASK-003-03"),
    "1P over/under": _not_connected("TASK-004-03"),
    "Form": _not_connected("TASK-005-02"),
    "Odds": _not_connected("TASK-006-03"),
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
            results.append(StepResult(name, False, str(exc)))
    return results


def daily_update(session: Session) -> list[StepResult]:
    return _run(session, list(FETCHERS))


def refresh_odds(session: Session) -> list[StepResult]:
    return _run(session, ["Odds"])
