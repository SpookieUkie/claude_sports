import pytest

from nhl.db import init_db, make_engine, session_factory
from nhl.teams.seed import seed_teams
from nhl.workbook import import_all

SEASON = "20242025"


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


@pytest.fixture(scope="session")
def _loaded_engine():
    engine = make_engine("sqlite:///:memory:")
    init_db(engine)
    s = session_factory(engine)()
    import_all(s, SEASON)
    s.close()
    return engine


@pytest.fixture
def loaded(_loaded_engine):
    """A session over a DB loaded with every workbook tab (read-only use)."""
    s = session_factory(_loaded_engine)()
    yield s
    s.rollback()
    s.close()
