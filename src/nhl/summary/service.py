"""Assemble the Daily Summary for a date from stored data (TASK-007-04)."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from nhl.calc.summary import GameRow, TeamInputs, TeamRow, game_metrics, team_metrics
from nhl.config import current_season_id, load_settings
from nhl.form.query import form_for
from nhl.models.game import Game
from nhl.models.ou_record import OuRecord
from nhl.models.period_stats import TeamPeriodStats
from nhl.models.team import Team
from nhl.models.team_form import TeamForm
from nhl.odds.query import MarketStatus, TeamOdds, market_status, odds_for_game
from nhl.schedule.query import games_on
from nhl.stats.ou_compute import season_label


@dataclass
class TeamView:
    team_id: int
    name: str
    abbrev: str | None
    row: TeamRow
    odds: TeamOdds
    missing: list[str] = field(default_factory=list)


@dataclass
class GameView:
    game_id: int
    start_time: str
    visitor: TeamView
    home: TeamView
    calc: GameRow
    game_total: float | None


@dataclass
class SourceFreshness:
    name: str
    fetched_at: datetime | None
    stale: bool = False


@dataclass
class Summary:
    date: date
    games: list[GameView]
    freshness: list[SourceFreshness]
    markets: list[MarketStatus]
    threshold: float

    @property
    def plays(self) -> int:
        return sum(1 for g in self.games if g.calc.play)


def _team_view(session: Session, season_id: str, d: date, game: Game, team: Team, side: str,
               odds: TeamOdds) -> TeamView:
    missing = []
    allstats = session.get(TeamPeriodStats, (season_id, "all", team.id))
    venue = session.get(TeamPeriodStats, (season_id, "road" if side == "visitor" else "home", team.id))
    ou = session.scalar(select(OuRecord).where(OuRecord.split == "all", OuRecord.team_id == team.id,
                                               OuRecord.season == season_label(season_id)))
    form: TeamForm | None = form_for(session, d, team.id)
    if allstats is None:
        missing.append("goals by period")
    if venue is None:
        missing.append(f"goals by period ({'road' if side == 'visitor' else 'home'})")
    if ou is None:
        missing.append("1P over/under record")
    if form is None:
        missing.append("form (covers)")
    a = allstats
    inputs = TeamInputs(
        gp=a.gp if a else None, w=a.w if a else None, l=a.l if a else None, ot=a.ot if a else None,
        gfa=form.season_gfa if form else None, gaa=form.season_gaa if form else None,
        pp_gf=a.pp_gf if a else None, sh_gf=a.sh_gf if a else None,
        gf=a.gf if a else None, ga=a.ga if a else None,
        gf_p1=a.gf_p1 if a else None, ga_p1=a.ga_p1 if a else None,
        venue_avg_gf_p1=venue.avg_gf_p1 if venue else None, venue_avg_ga_p1=venue.avg_ga_p1 if venue else None,
        overs=ou.overs if ou else None, unders=ou.unders if ou else None,
        streak_su=form.streak_su if form else None, streak_ou=form.streak_ou if form else None,
    )
    return TeamView(team.id, team.full_name, team.abbrev, team_metrics(inputs), odds, missing)


def freshness(session: Session, season_id: str, d: date, stale_hours: float) -> tuple[list[SourceFreshness], list[MarketStatus]]:
    markets = market_status(session, d, stale_hours)
    by_market = {m.market: m for m in markets}
    out = [
        SourceFreshness("Schedule", session.scalar(select(func.max(Game.updated_at)))),
        SourceFreshness("Goals by period", session.scalar(
            select(func.max(TeamPeriodStats.fetched_at)).where(TeamPeriodStats.season_id == season_id))),
        SourceFreshness("1P over/under", session.scalar(select(func.max(OuRecord.fetched_at)).where(
            OuRecord.season == season_label(season_id)))),
        SourceFreshness("Form", session.scalar(select(func.max(TeamForm.fetched_at)).where(TeamForm.form_date == d))),
        SourceFreshness("Odds", by_market["game"].fetched_at, by_market["game"].stale),
        SourceFreshness("1P odds", by_market["p1"].fetched_at, by_market["p1"].stale),
    ]
    return out, markets


def build_summary(session: Session, d: date, season_id: str | None = None,
                  threshold: float | None = None) -> Summary:
    settings = load_settings()
    season_id = season_id or current_season_id(d)
    threshold = settings.play_threshold if threshold is None else threshold
    games = []
    for g in games_on(session, d):
        odds = odds_for_game(session, d, g)
        v = _team_view(session, season_id, d, g, g.visitor, "visitor", odds[g.visitor_id])
        h = _team_view(session, season_id, d, g, g.home, "home", odds[g.home_id])
        games.append(GameView(
            game_id=g.id, start_time=g.start_time.strftime("%-I:%M %p") if g.start_time else "TBD",
            visitor=v, home=h, calc=game_metrics(v.row, h.row, threshold),
            game_total=odds[g.visitor_id].game_total or odds[g.home_id].game_total,
        ))
    fresh, markets = freshness(session, season_id, d, settings.odds_stale_hours)
    return Summary(d, games, fresh, markets, threshold)
