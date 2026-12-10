from nhl import cli


def test_empty(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("DB_URL", f"sqlite:///{tmp_path}/t.db")
    cli.main(["teams", "seed"])
    cli.main(["teams", "unresolved"])
    assert "All team names resolve." in capsys.readouterr().out


def test_alias_add_clears(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("DB_URL", f"sqlite:///{tmp_path}/t.db")
    cli.main(["teams", "seed"])
    from nhl.cli import _session
    from nhl.teams.resolver import resolve

    s, _ = _session()
    assert resolve(s, "covers", "WINN") is None
    s.commit()
    cli.main(["teams", "unresolved"])
    assert "WINN" in capsys.readouterr().out
    assert cli.main(["teams", "alias", "add", "covers", "WINN", "WIN"]) == 0
    cli.main(["teams", "unresolved"])
    assert "All team names resolve." in capsys.readouterr().out
    s2, _ = _session()
    assert resolve(s2, "covers", "WINN").full_name == "Winnipeg Jets"
