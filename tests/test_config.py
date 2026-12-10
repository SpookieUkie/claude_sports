from nhl.config import load_settings


def test_defaults():
    s = load_settings({})
    assert s.db_url == "sqlite:///data/nhl.db"
    assert s.season_id == "20242025"
    assert s.tz == "America/New_York"
    assert s.play_threshold == 0.58


def test_env_override():
    s = load_settings({"SEASON_ID": "20232024", "PLAY_THRESHOLD": "0.6"})
    assert s.season_id == "20232024"
    assert s.play_threshold == 0.6
