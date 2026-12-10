from nhl.summary import actions


def test_all_ok(session, monkeypatch):
    monkeypatch.setattr(actions, "FETCHERS", {k: (lambda s: "ok") for k in actions.FETCHERS})
    res = actions.daily_update(session)
    assert [r.ok for r in res] == [True] * 5


def test_one_fails(session, monkeypatch):
    def boom(s):
        raise RuntimeError("couldn't reach centsports")

    f = {k: (lambda s: "ok") for k in actions.FETCHERS}
    f["Odds"] = boom
    monkeypatch.setattr(actions, "FETCHERS", f)
    res = {r.source: r for r in actions.daily_update(session)}
    assert not res["Odds"].ok and "centsports" in res["Odds"].message
    assert sum(r.ok for r in res.values()) == 4


def test_refresh_odds_only(session):
    res = actions.refresh_odds(session)
    assert [r.source for r in res] == ["Odds"] and not res[0].ok
