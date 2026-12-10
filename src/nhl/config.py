"""Settings from environment variables (REQ-001-05)."""

from __future__ import annotations

import os
from datetime import date
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SOURCE_DIR = REPO_ROOT / "docs" / "product" / "source"
CSV_DIR = SOURCE_DIR / "csv"


def current_season_id(today: date | None = None) -> str:
    """NHL season id for a date: September onward belongs to the season starting that year."""
    d = today or date.today()
    start = d.year if d.month >= 9 else d.year - 1
    return f"{start}{start + 1}"


@dataclass(frozen=True)
class Settings:
    db_url: str = "sqlite:///data/nhl.db"
    season_id: str = "20242025"
    tz: str = "America/New_York"
    play_threshold: float = 0.58
    odds_stale_hours: float = 6.0
    p1_total_line: float = 1.5
    user_agent: str = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) nhl-first-period/0.2"


def load_settings(env: dict[str, str] | None = None) -> Settings:
    env = dict(os.environ if env is None else env)
    d = Settings()
    return Settings(
        db_url=env.get("DB_URL", d.db_url),
        season_id=env.get("SEASON_ID") or current_season_id(),
        tz=env.get("TZ_NAME", d.tz),
        play_threshold=float(env.get("PLAY_THRESHOLD", d.play_threshold)),
        odds_stale_hours=float(env.get("ODDS_STALE_HOURS", d.odds_stale_hours)),
        p1_total_line=float(env.get("P1_TOTAL_LINE", d.p1_total_line)),
        user_agent=env.get("USER_AGENT", d.user_agent),
    )
