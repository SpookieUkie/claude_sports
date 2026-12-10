import pytest
from fastapi.testclient import TestClient

from nhl.db import init_db, make_engine, session_factory
from nhl.web.app import create_app
from nhl.workbook import import_all


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    url = f"sqlite:///{tmp_path_factory.mktemp('db')}/web.db"
    engine = make_engine(url)
    init_db(engine)
    with session_factory(engine)() as s:
        import_all(s, "20242025")
    return TestClient(create_app(url))


def test_renders_fixture_date(client):
    page = client.get("/")
    assert page.status_code == 200 and "Daily Update" in page.text and "Refresh Odds" in page.text
    data = client.get("/api/summary", params={"date": "2025-03-20"}).json()
    assert len(data["games"]) == 14
    plays = [g for g in data["games"] if g["play"]]
    assert [(g["v"]["n"], g["h"]["n"]) for g in plays] == [("Philadelphia Flyers", "Washington Capitals")]


def test_navigation_links(client):
    page = client.get("/").text
    for control in ('id="prev"', 'id="today"', 'id="next"', 'id="pick"'):
        assert control in page


def test_threshold_param(client):
    data = client.get("/api/summary", params={"date": "2025-03-20", "threshold": 0.5}).json()
    assert sum(1 for g in data["games"] if g["play"]) > 1


def test_empty_state(client):
    assert client.get("/api/summary", params={"date": "2025-07-01"}).json()["games"] == []
    assert client.get("/api/summary", params={"date": "nope"}).status_code == 400


def test_actions_report_failures(client, monkeypatch):
    from nhl.summary import actions

    def boom(s):
        raise RuntimeError("offline")

    monkeypatch.setattr(actions, "FETCHERS", {k: boom for k in actions.FETCHERS})
    res = client.post("/api/actions/refresh-odds").json()["results"]
    assert res[0]["source"] == "Odds" and not res[0]["ok"] and res[0]["message"] == "offline"
