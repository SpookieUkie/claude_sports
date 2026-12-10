"""NHL public APIs: schedule (api-web.nhle.com) and team stats (api.nhle.com/stats).

Endpoints verified on 2026-12-09 (see ADR-002/003):
- https://api-web.nhle.com/v1/schedule/{YYYY-MM-DD}  -> gameWeek[].games[] (7 days from the date)
- https://api.nhle.com/stats/rest/en/team/goalsbyperiod?cayenneExp=...  -> season aggregates per team
- same with isGame=true&isAggregate=false -> one row per team per game (period goals, homeRoad)
"""

from __future__ import annotations

from datetime import date, datetime, time, timedelta, timezone
from urllib.parse import quote
from zoneinfo import ZoneInfo

from sqlalchemy import delete
from sqlalchemy.orm import Session

from nhl.ingest.http import FetchError, GetJson, get_json
from nhl.models.period_stats import TeamPeriodStats
from nhl.models.team_game import TeamGame
from nhl.schedule.importer import upsert_game
from nhl.teams.resolver import resolve

STATS = "https://api.nhle.com/stats/rest/en/team/goalsbyperiod"
SCHEDULE = "https://api-web.nhle.com/v1/schedule/{d}"
ET = ZoneInfo("America/New_York")
SPLIT_FILTER = {"all": "", "home": ' and homeRoad="H"', "road": ' and homeRoad="R"'}


def stats_url(season_id: str, split: str, game_rows: bool = False, start: int = 0, limit: int = 100) -> str:
    exp = f"seasonId={season_id} and gameTypeId=2{SPLIT_FILTER[split]}"
    extra = "&isAggregate=false&isGame=true" if game_rows else ""
    return f"{STATS}?cayenneExp={quote(exp)}&start={start}&limit={limit}{extra}"


def fetch_goals_by_period(session: Session, season_id: str, split: str, get: GetJson = get_json) -> int:
    """Refresh one split atomically (REQ-003-03, REQ-003-05)."""
    url = stats_url(season_id, split)
    data = get(url).get("data", [])
    now = datetime.now()
    rows = []
    for r in data:
        team = resolve(session, "nhl_stats", r.get("teamFullName"))
        if team is None:
            raise FetchError(f"unknown team name from nhl.com: {r.get('teamFullName')!r}")
        rows.append(TeamPeriodStats(
            season_id=season_id, split=split, team_id=team.id,
            gp=r["gamesPlayed"], w=r["wins"], l=r["losses"], ot=r.get("otLosses") or 0, pts=r["points"],
            pts_pct=r.get("pointPct") or 0.0, ev_gf=r["evGoalsFor"], pp_gf=r["ppGoalsFor"], sh_gf=r["shGoalsFor"],
            gf=r["goalsFor"], gf_p1=r["period1GoalsFor"], gf_p2=r["period2GoalsFor"],
            gf_p3=r["period3GoalsFor"], gf_ot=r["periodOtGoalsFor"], ga=r["goalsAgainst"],
            ga_p1=r["period1GoalsAgainst"], ga_p2=r["period2GoalsAgainst"], ga_p3=r["period3GoalsAgainst"],
            ga_ot=r["periodOtGoalsAgainst"], fetched_at=now, source_url=url,
        ))
    if len(rows) != 32:
        raise FetchError(f"nhl.com returned {len(rows)} teams for {split}, expected 32; kept previous data")
    session.execute(delete(TeamPeriodStats).where(TeamPeriodStats.season_id == season_id,
                                                  TeamPeriodStats.split == split))
    session.add_all(rows)
    session.flush()
    return len(rows)


def fetch_team_games(session: Session, season_id: str, get: GetJson = get_json, page: int = 100) -> int:
    """Per-team game lines for the season (used for 1P over/under records and settling plays)."""
    start, total, n = 0, None, 0
    now = datetime.now()
    while total is None or start < total:
        payload = get(stats_url(season_id, "all", game_rows=True, start=start, limit=page))
        total = payload.get("total", 0)
        data = payload.get("data", [])
        if not data:
            break
        for r in data:
            team = resolve(session, "nhl_stats", r.get("teamFullName"))
            if team is None:
                raise FetchError(f"unknown team name from nhl.com: {r.get('teamFullName')!r}")
            session.merge(TeamGame(
                season_id=season_id, nhl_game_id=r["gameId"], team_id=team.id,
                game_date=date.fromisoformat(r["gameDate"][:10]), home_road=r["homeRoad"],
                opponent_abbrev=r.get("opponentTeamAbbrev"), gf=r["goalsFor"], ga=r["goalsAgainst"],
                gf_p1=r["period1GoalsFor"], ga_p1=r["period1GoalsAgainst"], fetched_at=now))
            n += 1
        start += len(data)
    session.flush()
    return n


def _team_name(t: dict) -> str:
    place = (t.get("placeName") or {}).get("default", "")
    common = (t.get("commonName") or {}).get("default", "")
    return f"{place} {common}".strip()


def fetch_schedule(session: Session, start: date, days: int = 7, get: GetJson = get_json) -> int:
    """Upsert regular-season and playoff games from `start` for about `days` days (REQ-002-04)."""
    n, d, end = 0, start, start + timedelta(days=days - 1)
    while d <= end:
        payload = get(SCHEDULE.format(d=d.isoformat()))
        weeks = payload.get("gameWeek", [])
        for day in weeks:
            for g in day.get("games", []):
                if g.get("gameType") not in (2, 3):
                    continue
                kick = datetime.fromisoformat(g["startTimeUTC"].replace("Z", "+00:00")).astimezone(ET)
                v = resolve(session, "nhl_abbrev", g["awayTeam"].get("abbrev")) or resolve(
                    session, "schedule", _team_name(g["awayTeam"]))
                h = resolve(session, "nhl_abbrev", g["homeTeam"].get("abbrev")) or resolve(
                    session, "schedule", _team_name(g["homeTeam"]))
                if v is None or h is None:
                    continue
                upsert_game(session, str(g.get("season")), kick.date(), time(kick.hour, kick.minute),
                            v.id, h.id, source_game_id=str(g["id"]))
                n += 1
        if not weeks:
            break
        d = date.fromisoformat(weeks[-1]["date"]) + timedelta(days=1)
    session.flush()
    return n


def utc_to_et_date(iso_utc: str) -> date:
    return datetime.fromisoformat(iso_utc.replace("Z", "+00:00")).astimezone(timezone.utc).astimezone(ET).date()
