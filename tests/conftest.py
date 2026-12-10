import pytest

from nhl.db import init_db, make_engine, session_factory
from nhl.teams.seed import seed_teams


@pytest.fixture
def session():
    engine = make_engine("sqlite:///:memory:")
    init_db(engine)
    s = session_factory(engine)()
    yield s
    s.close()


@pytest.fixture
def seeded(session):
    seed_teams(session)
    return session
