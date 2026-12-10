"""covers.com printsheet -> team form (TASK-005-02). Verified layout 2026-12-09: the stats table has one
24-cell row per team (blank, code, season W L OL SL GFA GAA PP% PK%, home/away x6, last 5 x6, SU, O/U)
under a banner like 'Thursday, Dec 10'."""

from __future__ import annotations

from datetime import date, datetime

from bs4 import BeautifulSoup
from sqlalchemy import delete
from sqlalchemy.orm import Session

from nhl.form.importer import banner_date, row_to_form
from nhl.ingest.http import FetchError, GetText, get_text
from nhl.models.team_form import TeamForm
from nhl.teams.resolver import resolve

URL = "https://www.covers.com/sport/hockey/nhl/printsheet"


def parse_printsheet(html: str, season_id: str) -> tuple[date, list[list[str]]]:
    soup = BeautifulSoup(html, "html.parser")
    banner_date_value: date | None = None
    rows: list[list[str]] = []
    for tr in soup.find_all("tr"):
        cells = [c.get_text(" ", strip=True) for c in tr.find_all(["td", "th"], recursive=False)]
        if banner_date_value is None and len(cells) == 1 and "COVERS" in cells[0].upper():
            try:
                banner_date_value = banner_date(cells[0], season_id)
            except ValueError:
                pass
        if len(cells) == 24 and cells[1] and cells[1] != "Team" and cells[2].isdigit():
            rows.append(cells)
    if banner_date_value is None or not rows:
        raise FetchError("covers printsheet layout not recognised (no banner date or no team rows)")
    return banner_date_value, rows


def fetch_form(session: Session, season_id: str, get: GetText = get_text) -> tuple[date, int]:
    d, rows = parse_printsheet(get(URL), season_id)
    now = datetime.now()
    forms = []
    for r in rows:
        team = resolve(session, "covers", r[1])
        if team is None:
            raise FetchError(f"unknown covers team code {r[1]!r}; add it with `nhl teams alias add covers ...`")
        forms.append(row_to_form(d, team.id, r, now))
    session.execute(delete(TeamForm).where(TeamForm.form_date == d))
    session.add_all(forms)
    session.flush()
    return d, len(forms)
