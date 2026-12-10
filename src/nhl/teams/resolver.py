"""Team-name normalisation and resolution (REQ-001-03)."""

from __future__ import annotations

import re
import unicodedata
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from nhl.models.team import Team, TeamAlias, UnresolvedName


def normalize(name: str) -> str:
    text = unicodedata.normalize("NFKD", name)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.replace(".", "")
    text = re.sub(r"\s+", " ", text).strip()
    return text.casefold()


def resolve(session: Session, source: str, name: str | None, record: bool = True) -> Team | None:
    """Return the team for a source's spelling, or None (and record it) if unknown."""
    if name is None or not str(name).strip():
        return None
    norm = normalize(str(name))
    alias = session.scalar(
        select(TeamAlias).where(TeamAlias.source == source, TeamAlias.normalized == norm)
    )
    if alias is not None:
        return alias.team
    team_ids = set(session.scalars(select(TeamAlias.team_id).where(TeamAlias.normalized == norm)))
    if len(team_ids) == 1:
        return session.get(Team, team_ids.pop())
    if record:
        _record_unresolved(session, source, str(name).strip())
    return None


def _record_unresolved(session: Session, source: str, name: str) -> None:
    row = session.scalar(
        select(UnresolvedName).where(UnresolvedName.source == source, UnresolvedName.name == name)
    )
    if row is None:
        session.add(UnresolvedName(source=source, name=name, count=1, first_seen=datetime.now()))
    else:
        row.count += 1
    session.flush()


def add_alias(session: Session, source: str, alias: str, team: Team) -> None:
    norm = normalize(alias)
    existing = session.scalar(
        select(TeamAlias).where(TeamAlias.source == source, TeamAlias.normalized == norm)
    )
    if existing is None:
        session.add(TeamAlias(team_id=team.id, source=source, alias=alias, normalized=norm))
    for row in session.scalars(select(UnresolvedName).where(UnresolvedName.source == source)):
        if normalize(row.name) == norm:
            session.delete(row)
    session.flush()


def unresolved(session: Session) -> list[UnresolvedName]:
    return list(session.scalars(select(UnresolvedName).order_by(UnresolvedName.first_seen.desc())))
