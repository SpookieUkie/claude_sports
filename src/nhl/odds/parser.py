"""Parse centsports-style odds blocks from a row grid (TASK-006-01, REQ-006-02)."""

from __future__ import annotations

import re
from dataclasses import dataclass

ODDS_RE = re.compile(r"^(?:[OU] )?(?P<line>[+-]?\d+(?:\.\d+)?) ?\((?P<price>[+-]?\d+)\)$")
ML_RE = re.compile(r"^[+-]?\d{3,4}$")


@dataclass
class ParsedLine:
    team: str
    start_time_text: str | None
    spread_line: float | None
    spread_price: int | None
    moneyline: int | None
    total_line: float | None
    total_price: int | None


def parse_line_price(text: str | None) -> tuple[float | None, int | None]:
    m = ODDS_RE.match((text or "").strip())
    if not m:
        return None, None
    return float(m.group("line")), int(m.group("price"))


def _cell(rows: list[list[str]], i: int, j: int) -> str:
    return rows[i][j].strip() if i < len(rows) and j < len(rows[i]) else ""


def _is_team(text: str) -> bool:
    return bool(text) and bool(re.fullmatch(r"[A-Za-zÀ-ÿ .'\-]+", text)) and text.upper() not in (
        "SPREAD", "MONEYLINE", "TOTAL", "ARROW")


def parse_odds_rows(rows: list[list[str]]) -> list[ParsedLine]:
    out: list[ParsedLine] = []
    start_time = None
    for i in range(len(rows)):
        a, b = _cell(rows, i, 0), _cell(rows, i, 1)
        if b.upper() == "SPREAD":
            start_time = a or None
            continue
        if not _is_team(a):
            continue
        spread_line, spread_price = parse_line_price(b)
        ml_text = _cell(rows, i, 2)
        moneyline = int(ml_text) if ML_RE.match(ml_text) else None
        total_line = total_price = None
        for k in (i, i + 1):
            total_line, total_price = parse_line_price(_cell(rows, k, 3))
            if total_line is not None:
                break
        if spread_line is None and moneyline is None:
            continue
        out.append(ParsedLine(a, start_time, spread_line, spread_price, moneyline, total_line, total_price))
    return out
