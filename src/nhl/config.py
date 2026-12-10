"""Settings from environment variables (REQ-001-05)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SOURCE_DIR = REPO_ROOT / "docs" / "product" / "source"
CSV_DIR = SOURCE_DIR / "csv"


@dataclass(frozen=True)
class Settings:
    db_url: str = "sqlite:///data/nhl.db"
    season_id: str = "20242025"
    tz: str = "America/New_York"
    play_threshold: float = 0.58
    odds_stale_hours: float = 6.0


def load_settings(env: dict[str, str] | None = None) -> Settings:
    env = dict(os.environ if env is None else env)
    d = Settings()
    return Settings(
        db_url=env.get("DB_URL", d.db_url),
        season_id=env.get("SEASON_ID", d.season_id),
        tz=env.get("TZ_NAME", d.tz),
        play_threshold=float(env.get("PLAY_THRESHOLD", d.play_threshold)),
        odds_stale_hours=float(env.get("ODDS_STALE_HOURS", d.odds_stale_hours)),
    )
