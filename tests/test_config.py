from datetime import date

from nhl.config import current_season_id, load_settings


def test_defaults():
    s = load_settings({})
    assert s.db_url == "sqlite:///data/nhl.db"
    assert s.season_id == current_season_id()
    assert s.tz == "America/New_York"
    assert s.play_threshold == 0.58


def test_env_override():
    s = load_settings({"SEASON_ID": "20232024", "PLAY_THRESHOLD": "0.6"})
    assert s.season_id == "20232024"
    assert s.play_threshold == 0.6


def test_current_season_id():
    assert current_season_id(date(2025, 3, 20)) == "20242025"
    assert current_season_id(date(2026, 12, 9)) == "20262027"
    assert current_season_id(date(2026, 9, 1)) == "20262027"
