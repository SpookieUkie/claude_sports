"""Small helpers for reading the workbook CSV exports."""

from __future__ import annotations

import csv
from pathlib import Path


def read_rows(path: Path) -> list[list[str]]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.reader(f))


def num(value: str | None) -> float | None:
    if value is None:
        return None
    v = str(value).strip()
    if v in ("", "--", "#REF!"):
        return None
    try:
        return float(v)
    except ValueError:
        return None


def intval(value: str | None) -> int | None:
    n = num(value)
    return None if n is None else round(n)
