"""Team form lookup (TASK-005-03)."""

from __future__ import annotations

from datetime import date

from sqlalchemy.orm import Session

from nhl.models.team_form import TeamForm


def form_for(session: Session, d: date, team_id: int) -> TeamForm | None:
    return session.get(TeamForm, (d, team_id))
