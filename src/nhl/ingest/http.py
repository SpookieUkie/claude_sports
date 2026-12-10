"""Shared HTTP client for the live fetchers."""

from __future__ import annotations

import time
from collections.abc import Callable
from typing import Any

import httpx

from nhl.config import load_settings

GetText = Callable[[str], str]
GetJson = Callable[[str], Any]


class FetchError(RuntimeError):
    pass


def _client() -> httpx.Client:
    s = load_settings()
    return httpx.Client(headers={"User-Agent": s.user_agent, "Accept-Language": "en-US,en;q=0.9"},
                        timeout=30, follow_redirects=True)


def get_text(url: str, retries: int = 2) -> str:
    last: Exception | None = None
    for attempt in range(retries + 1):
        try:
            with _client() as c:
                r = c.get(url)
                r.raise_for_status()
                return r.text
        except httpx.HTTPError as exc:
            last = exc
            time.sleep(1.5 * (attempt + 1))
    raise FetchError(f"couldn't reach {httpx.URL(url).host}: {last}")


def get_json(url: str) -> Any:
    import json

    return json.loads(get_text(url))
