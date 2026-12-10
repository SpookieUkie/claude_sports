"""Fixture tests for the live fetchers, using page and API shapes captured on 2026-12-09."""

from datetime import date

import pytest
from sqlalchemy import select

from nhl.ingest import centsports, covers, nhl_api
from nhl.ingest.http import FetchError
from nhl.models.game import Game
from nhl.models.period_stats import TeamPeriodStats
from nhl.models.team_game import TeamGame
from nhl.stats.ou_compute import compute_ou_records

SEASON = "20262027"

COVERS_HTML = """<table><tr><td>Thursday, Dec 10 For all the latest stats visit COVERS.COM</td></tr></table>
<table><tr><th>Team</th></tr>
<tr>{}</tr><tr>{}</tr></table>""".format(
    "".join(f"<td>{c}</td>" for c in ["", "ANA", "18", "10", "2", "1", "3.1", "2.9", "22.0", "80.1",
                                       "10", "4", "1", "0", "3.3", "2.7", "3", "2", "0", "0", "3.0",
                                       "2.6", "W2", "O1"]),
    "".join(f"<td>{c}</td>" for c in ["", "UTAH", "15", "12", "3", "0", "2.9", "3.0", "19.5", "78.0",
                                       "7", "6", "2", "0", "2.8", "3.1", "2", "3", "0", "0", "2.4",
                                       "3.2", "L1", "U2"]))


def test_covers_parse_and_store(seeded):
    d, rows = covers.parse_printsheet(COVERS_HTML, SEASON)
    assert d == date(2026, 12, 10)
    assert [r[1] for r in rows] == ["ANA", "UTAH"]
    d2, n = covers.fetch_form(seeded, SEASON, get=lambda url: COVERS_HTML)
    assert (d2, n) == (d, 2)


def test_covers_layout_change_is_reported():
    with pytest.raises(FetchError):
        covers.parse_printsheet("<html><body>redesigned</body></html>", SEASON)


def _cents_table(utc, rows):
    body = "".join(
        f"<tr><td><small>{place}</small>{common}</td><td>{spread}</td><td>{ml}</td><td>{total}</td></tr>"
        for place, common, spread, ml, total in rows)
    return f'<table><thead><tr><th><time datetime="{utc}">x</time></th></tr></thead><tbody>{body}</tbody></table>'


CENTS_HTML = _cents_table("2026-12-11T00:00:00Z", [
    ("Utah", "Mammoth", "+1.5 (-170)", "+136", "O 6.5 (-135)"),
    ("Anaheim", "Ducks", "-1.5 (+150)", "-160", "U 6.5 (+115)"),
]) + _cents_table("2026-12-11T03:00:00Z", [
    ("Boston", "Bruins", "-", "-", "-"),
    ("Calgary", "Flames", "-", "-", "-"),
])


def test_centsports_groups_by_eastern_date():
    by_date = centsports.parse_page(CENTS_HTML)
    # 00:00Z and 03:00Z on Dec 11 are both the evening of Dec 10 in New York.
    assert list(by_date) == [date(2026, 12, 10)]
    lines = by_date[date(2026, 12, 10)]
    assert [ln.team for ln in lines] == ["Utah Mammoth", "Anaheim Ducks"]
    assert lines[0].spread_line == 1.5 and lines[0].spread_price == -170
    assert lines[0].moneyline == 136 and lines[1].moneyline == -160
    assert lines[0].total_line == 6.5 and lines[0].total_price == -135
    assert lines[0].start_time_text == "7:00 PM ET"


def test_nhl_schedule_upserts_games(seeded):
    payload = {"gameWeek": [{"date": "2026-12-10", "games": [
        {"id": 2026020450, "season": 20262027, "gameType": 2, "startTimeUTC": "2026-12-11T00:00:00Z",
         "awayTeam": {"abbrev": "UTA", "placeName": {"default": "Utah"}, "commonName": {"default": "Mammoth"}},
         "homeTeam": {"abbrev": "ANA", "placeName": {"default": "Anaheim"}, "commonName": {"default": "Ducks"}}},
        {"id": 1, "season": 20262027, "gameType": 1, "startTimeUTC": "2026-12-11T00:00:00Z",
         "awayTeam": {"abbrev": "BOS"}, "homeTeam": {"abbrev": "CGY"}},
    ]}]}
    calls = []

    def get(url):
        calls.append(url)
        return payload if len(calls) == 1 else {"gameWeek": []}

    assert nhl_api.fetch_schedule(seeded, date(2026, 12, 10), days=1, get=get) == 1
    g = seeded.scalars(select(Game)).one()
    assert g.game_date == date(2026, 12, 10) and g.start_time.hour == 19


def _stats_row(name, gf_p1=20, ga_p1=15):
    return {"teamFullName": name, "gamesPlayed": 30, "wins": 15, "losses": 10, "otLosses": 5, "points": 35,
            "pointPct": 0.58, "evGoalsFor": 60, "ppGoalsFor": 20, "shGoalsFor": 2, "goalsFor": 90,
            "period1GoalsFor": gf_p1, "period2GoalsFor": 30, "period3GoalsFor": 35, "periodOtGoalsFor": 5,
            "goalsAgainst": 80, "period1GoalsAgainst": ga_p1, "period2GoalsAgainst": 30,
            "period3GoalsAgainst": 30, "periodOtGoalsAgainst": 5}


def test_goals_by_period_requires_all_teams(seeded):
    from nhl.models.team import Team
    names = [t.full_name for t in seeded.scalars(select(Team))]
    names = ["Montréal Canadiens" if "Montr" in n else n for n in names]
    assert nhl_api.fetch_goals_by_period(seeded, SEASON, "all",
                                         get=lambda url: {"data": [_stats_row(n) for n in names]}) == 32
    assert seeded.scalar(select(TeamPeriodStats.gf_p1).limit(1)) == 20
    with pytest.raises(FetchError):
        nhl_api.fetch_goals_by_period(seeded, SEASON, "all",
                                      get=lambda url: {"data": [_stats_row(n) for n in names[:5]]})
    # The failed refresh did not remove the good data.
    assert len(seeded.scalars(select(TeamPeriodStats)).all()) == 32


def test_team_games_feed_computed_ou(seeded):
    games = [
        {"teamFullName": "Anaheim Ducks", "gameId": 10 + i, "gameDate": f"2026-10-{10 + i}", "homeRoad": hr,
         "opponentTeamAbbrev": "BOS", "goalsFor": 3, "goalsAgainst": 2, "period1GoalsFor": p1f,
         "period1GoalsAgainst": p1a}
        for i, (hr, p1f, p1a) in enumerate([("H", 1, 1), ("H", 0, 1), ("R", 2, 0), ("R", 1, 0)])]
    pages = [{"total": 4, "data": games[:2]}, {"total": 4, "data": games[2:]}]
    n = nhl_api.fetch_team_games(seeded, SEASON, get=lambda url: pages.pop(0), page=2)
    assert n == 4 and len(seeded.scalars(select(TeamGame)).all()) == 4
    compute_ou_records(seeded, SEASON)
    from nhl.models.ou_record import OuRecord
    recs = {r.split: (r.overs, r.unders) for r in seeded.scalars(select(OuRecord))}
    assert recs["all"] == (2, 2) and recs["home"] == (1, 1) and recs["road"] == (1, 1)
