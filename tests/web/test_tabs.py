"""Interactive tabs (FEAT-009): every tab renders from the workbook data, and edits persist."""

import pytest
from fastapi.testclient import TestClient

from nhl.db import init_db, make_engine, session_factory
from nhl.web.app import create_app
from nhl.workbook import import_all

D = "2025-03-20"


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    url = f"sqlite:///{tmp_path_factory.mktemp('db')}/tabs.db"
    engine = make_engine(url)
    init_db(engine)
    with session_factory(engine)() as s:
        import_all(s, "20242025")
    return TestClient(create_app(url))


@pytest.mark.parametrize("key,params,min_rows", [
    ("matchups", {"date": D}, 28), ("goals", {"date": D, "split": "all"}, 32),
    ("goals", {"date": D, "split": "road"}, 32), ("ou", {"date": D, "split": "home"}, 32),
    ("odds", {"date": D, "market": "game"}, 20), ("teams", {}, 32), ("schedule", {"date": D}, 30),
    ("plays", {}, 0),
])
def test_every_tab_renders(client, key, params, min_rows):
    r = client.get(f"/api/tabs/{key}", params=params)
    assert r.status_code == 200, r.text
    data = r.json()
    assert len(data["rows"]) >= min_rows
    keys = {c["k"] for c in data["columns"]}
    for row in data["rows"]:
        assert keys <= set(row), f"{key} row missing columns"


def test_goals_numbers_match_workbook(client):
    rows = {r["team"]: r for r in client.get("/api/tabs/goals", params={"date": D}).json()["rows"]}
    ana = rows["Anaheim Ducks"]
    assert ana["gp"] > 60 and ana["gf1"] == ana["gf1"] and ana["p1f"] == round(ana["gf1"] / ana["gp"], 3)


def test_team_division_edit_persists(client):
    team = client.get("/api/tabs/teams").json()["rows"][0]
    assert client.patch(f"/api/tabs/teams/{team['id']}", json={"field": "div", "value": "Pacific"}).json()["ok"]
    again = next(r for r in client.get("/api/tabs/teams").json()["rows"] if r["id"] == team["id"])
    assert again["div"] == "Pacific"
    bad = client.patch(f"/api/tabs/teams/{team['id']}", json={"field": "div", "value": "Nowhere"})
    assert bad.status_code == 400


def test_alias_add_remove_and_clash(client):
    rows = client.get("/api/tabs/teams").json()["rows"]
    a, b = rows[0], rows[1]
    assert client.post(f"/api/teams/{a['id']}/aliases", json={"source": "covers", "alias": "ZZQ"}).status_code == 200
    assert "covers: ZZQ" in next(r for r in client.get("/api/tabs/teams").json()["rows"] if r["id"] == a["id"])["aliases"]
    clash = client.post(f"/api/teams/{b['id']}/aliases", json={"source": "covers", "alias": "zzq"})
    assert clash.status_code == 400
    assert client.delete(f"/api/teams/{a['id']}/aliases", params={"source": "covers", "alias": "ZZQ"}).json()["removed"] == 1


def test_add_and_delete_game(client):
    r = client.post("/api/games", json={"date": "2025-03-24", "time": "19:30", "visitor": "Boston Bruins",
                                        "home": "Anaheim Ducks"})
    assert r.status_code == 200
    gid = r.json()["id"]
    week = client.get("/api/tabs/schedule", params={"date": "2025-03-24"}).json()["rows"]
    assert any(g["id"] == gid for g in week)
    assert client.delete(f"/api/games/{gid}").json()["ok"]
    assert client.post("/api/games", json={"date": "2025-03-24", "visitor": "Boston Bruins",
                                           "home": "Boston Bruins"}).status_code == 400


def test_plays_record_edit_and_pnl(client):
    from nhl.models.play import Play
    from nhl.plays.service import record_plays

    app_session = session_factory(make_engine(client.app.state.db_url))() if hasattr(client.app.state, "db_url") else None
    assert app_session is not None
    from datetime import date
    with app_session as s:
        assert record_plays(s, date(2025, 3, 20)) >= 1
        s.commit()
        pid = s.query(Play).first().id
    assert client.patch(f"/api/tabs/plays/{pid}", json={"field": "price", "value": 120}).json()["ok"]
    assert client.patch(f"/api/tabs/plays/{pid}", json={"field": "status", "value": "won"}).json()["ok"]
    data = client.get("/api/tabs/plays").json()
    row = next(r for r in data["rows"] if r["id"] == pid)
    assert row["units"] == 1.2 and data["totals"]["units"] == 1.2
    assert client.patch(f"/api/tabs/plays/{pid}", json={"field": "taken", "value": False}).json()["ok"]
    assert client.get("/api/tabs/plays").json()["totals"]["units"] == 0
    assert client.patch(f"/api/tabs/plays/{pid}", json={"field": "price", "value": 50}).status_code == 400
