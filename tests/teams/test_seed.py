from sqlalchemy import func, select

from nhl.models.team import Team, TeamAlias
from nhl.teams.seed import seed_teams


def test_32_teams(seeded):
    assert seeded.scalar(select(func.count(Team.id))) == 32
    names = set(seeded.scalars(select(Team.full_name)))
    assert {"Utah Hockey Club", "Vegas Golden Knights", "Seattle Kraken"} <= names


def test_aliases_by_source(seeded):
    utah = seeded.scalar(select(Team).where(Team.full_name == "Utah Hockey Club"))
    pairs = {(a.source, a.alias) for a in utah.aliases}
    assert ("covers", "Utah") in pairs
    assert ("schedule", "Arizona Coyotes") in pairs


def test_idempotent(seeded):
    before = seeded.scalar(select(func.count(TeamAlias.id)))
    seed_teams(seeded)
    assert seeded.scalar(select(func.count(TeamAlias.id))) == before
    assert seeded.scalar(select(func.count(Team.id))) == 32
