from nhl.summary import actions


def _ok(s):
    return "ok"


def test_all_ok(session, monkeypatch):
    monkeypatch.setattr(actions, "FETCHERS", {k: _ok for k in actions.FETCHERS})
    res = actions.daily_update(session)
    assert [r.source for r in res] == ["Schedule", "Goals by period", "1P over/under", "Form", "Odds", "Plays"]
    assert all(r.ok for r in res)


def test_one_fails(session, monkeypatch):
    def boom(s):
        raise RuntimeError("couldn't reach centsports")

    f = {k: _ok for k in actions.FETCHERS}
    f["Odds"] = boom
    monkeypatch.setattr(actions, "FETCHERS", f)
    res = {r.source: r for r in actions.daily_update(session)}
    assert not res["Odds"].ok and "centsports" in res["Odds"].message
    assert sum(r.ok for r in res.values()) == 5


def test_refresh_odds_only(session, monkeypatch):
    monkeypatch.setattr(actions, "FETCHERS", {k: _ok for k in actions.FETCHERS})
    res = actions.refresh_odds(session)
    # odds, then plays so a new signal captures its price
    assert [r.source for r in res] == ["Odds", "Plays"] and all(r.ok for r in res)
