"""Data for the workbook's other tabs, shown as interactive HTML tabs (FEAT-009).

Every tab returns the same shape so one table component renders them all:
    {"key", "title", "sub", "columns": [{"k", "l", "t", "g"?, "e"?, "opts"?, "scale"?}], "rows": [...], ...}
t (type): text | int | num1 | num2 | num3 | pct | odds | date | bool
e (edit): bool | int | num | text | select  -> saved with PATCH /api/tabs/{key}/{row id}
"""

from __future__ import annotations

from datetime import date, datetime, timedelta

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from nhl.config import current_season_id
from nhl.models.game import Game
from nhl.models.odds import OddsLine, OddsSnapshot
from nhl.models.ou_record import OuRecord
from nhl.models.period_stats import TeamPeriodStats
from nhl.models.play import Play
from nhl.models.team import Team, TeamAlias
from nhl.models.team_form import TeamForm
from nhl.models.team_game import TeamGame
from nhl.odds.query import fmt_line
from nhl.stats.ou_compute import season_label

DIVISIONS = ["Atlantic", "Metropolitan", "Central", "Pacific"]
SPLITS = ["all", "home", "road"]


def _c(k, label, t="int", **kw) -> dict:
    return {"k": k, "l": label, "t": t, **kw}


def _teams(session: Session) -> dict[int, Team]:
    return {t.id: t for t in session.scalars(select(Team))}


def _div(x, y):
    return round(x / y, 3) if y else None


# ---------------------------------------------------------------- Matchups (covers printsheet)
def matchups(session: Session, d: date) -> dict:
    fd = session.scalar(select(func.max(TeamForm.form_date)).where(TeamForm.form_date <= d))
    teams = _teams(session)
    playing = {}
    for g in session.scalars(select(Game).where(Game.game_date == d)):
        playing[g.visitor_id] = f"@ {teams[g.home_id].abbrev or teams[g.home_id].full_name}"
        playing[g.home_id] = f"vs {teams[g.visitor_id].abbrev or teams[g.visitor_id].full_name}"
    rows = []
    for f in session.scalars(select(TeamForm).where(TeamForm.form_date == fd)) if fd else []:
        t = teams[f.team_id]
        rows.append({
            "id": t.id, "team": t.full_name, "div": t.division, "today": playing.get(t.id, ""),
            "rec": f"{f.season_w}-{f.season_l}-{f.season_ol}-{f.season_sl}",
            "w": f.season_w, "gfa": f.season_gfa, "gaa": f.season_gaa, "pp": f.pp_pct, "pk": f.pk_pct,
            "ha": f"{f.ha_w}-{f.ha_l}-{f.ha_ol}-{f.ha_sl}", "hagf": f.ha_gfa, "haga": f.ha_gaa,
            "l5": f"{f.l5_w}-{f.l5_l}-{f.l5_ol}-{f.l5_sl}", "l5w": f.l5_w, "l5gf": f.l5_gfa, "l5ga": f.l5_gaa,
            "su": f.streak_su, "ou": f.streak_ou,
        })
    cols = [
        _c("team", "Team", "text"), _c("div", "Division", "text"), _c("today", "Today", "text"),
        _c("rec", "W-L-OL-SL", "text", g="SEASON"), _c("gfa", "GF/gm", "num2", g="SEASON", scale=1),
        _c("gaa", "GA/gm", "num2", g="SEASON", scale=-1), _c("pp", "PP%", "num1", g="SEASON", scale=1),
        _c("pk", "PK%", "num1", g="SEASON", scale=1),
        _c("ha", "W-L-OL-SL", "text", g="HOME/AWAY"), _c("hagf", "GF/gm", "num2", g="HOME/AWAY", scale=1),
        _c("haga", "GA/gm", "num2", g="HOME/AWAY", scale=-1),
        _c("l5", "W-L-OL-SL", "text", g="LAST 5"), _c("l5gf", "GF/gm", "num2", g="LAST 5", scale=1),
        _c("l5ga", "GA/gm", "num2", g="LAST 5", scale=-1),
        _c("su", "SU", "text", g="STREAK"), _c("ou", "O/U", "text", g="STREAK"),
    ]
    sub = (f"Team form from covers.com as of {fd.isoformat()}." if fd else "No team form stored yet.") + \
        " Home/Away is the split for tonight's venue on covers.com's sheet."
    return {"key": "matchups", "title": "NHL Matchups", "sub": sub, "asof": fd.isoformat() if fd else None,
            "columns": cols, "rows": sorted(rows, key=lambda r: (r["today"] == "", r["team"]))}


# ---------------------------------------------------------------- Goals by Period (nhl.com)
def goals(session: Session, season_id: str, split: str) -> dict:
    teams = _teams(session)
    rows = []
    for s in session.scalars(select(TeamPeriodStats).where(TeamPeriodStats.season_id == season_id,
                                                          TeamPeriodStats.split == split)):
        rows.append({
            "id": s.team_id, "team": teams[s.team_id].full_name, "gp": s.gp, "w": s.w, "l": s.l, "ot": s.ot,
            "pts": s.pts, "ptsp": s.pts_pct, "gf": s.gf, "gf1": s.gf_p1, "gf2": s.gf_p2, "gf3": s.gf_p3,
            "gfo": s.gf_ot, "ga": s.ga, "ga1": s.ga_p1, "ga2": s.ga_p2, "ga3": s.ga_p3, "gao": s.ga_ot,
            "p1f": _div(s.gf_p1, s.gp), "p1a": _div(s.ga_p1, s.gp), "p1t": _div(s.gf_p1 + s.ga_p1, s.gp),
            "fetched": s.fetched_at.isoformat(timespec="minutes") if s.fetched_at else None,
        })
    cols = [_c("team", "Team", "text"), _c("gp", "GP"), _c("w", "W"), _c("l", "L"), _c("ot", "OT"),
            _c("pts", "PTS", scale=1), _c("ptsp", "P%", "num3", scale=1)]
    cols += [_c(k, lab, g="GOALS FOR", scale=1 if k == "gf1" else 0) for k, lab in
             [("gf", "Total"), ("gf1", "P1"), ("gf2", "P2"), ("gf3", "P3"), ("gfo", "OT")]]
    cols += [_c(k, lab, g="GOALS AGAINST", scale=1 if k == "ga1" else 0) for k, lab in
             [("ga", "Total"), ("ga1", "P1"), ("ga2", "P2"), ("ga3", "P3"), ("gao", "OT")]]
    cols += [_c("p1f", "P1 GF/gm", "num3", g="1ST PERIOD PER GAME", scale=1),
             _c("p1a", "P1 GA/gm", "num3", g="1ST PERIOD PER GAME", scale=1),
             _c("p1t", "P1 total/gm", "num3", g="1ST PERIOD PER GAME", scale=1)]
    fetched = max((r["fetched"] for r in rows if r["fetched"]), default=None)
    return {"key": "goals", "title": "Goals by Period", "split": split, "season": season_id,
            "sub": f"nhl.com team goals by period, {season_label(season_id)} regular season, {split} games."
                   + (f" Fetched {fetched.replace('T', ' ')}." if fetched else ""),
            "columns": cols, "rows": sorted(rows, key=lambda r: r["team"])}


# ---------------------------------------------------------------- 1P over/under (evanalytics / computed)
def ou(session: Session, season_id: str, split: str) -> dict:
    teams = _teams(session)
    label = season_label(season_id)
    rows, srcs = [], set()
    for r in session.scalars(select(OuRecord).where(OuRecord.season == label, OuRecord.split == split)):
        n = r.overs + r.unders + r.pushes
        srcs.add(r.source_url)
        rows.append({"id": r.team_id, "team": teams[r.team_id].full_name, "o": r.overs, "u": r.unders,
                     "p": r.pushes, "n": n, "po": _div(r.overs, n), "pu": _div(r.unders, n),
                     "ou": r.over_units, "uu": r.under_units, "or": r.over_roi, "ur": r.under_roi})
    cols = [_c("team", "Team", "text"), _c("n", "Games"), _c("o", "Overs"), _c("u", "Unders"), _c("p", "Push"),
            _c("po", "% Over", "pct", scale=1), _c("pu", "% Under", "pct", scale=-1)]
    if any(r["ou"] is not None for r in rows):
        cols += [_c("ou", "Over units", "num2", g="UNITS", scale=1), _c("or", "Over ROI", "pct", g="UNITS"),
                 _c("uu", "Under units", "num2", g="UNITS", scale=1), _c("ur", "Under ROI", "pct", g="UNITS")]
    src = "; ".join(sorted(srcs)) or "nothing stored yet"
    return {"key": "ou", "title": "1st Period Over/Under", "split": split, "season": season_id,
            "sub": f"1st-period total 1.5 record per team, {label}, {split} games. Source: {src}.",
            "columns": cols, "rows": sorted(rows, key=lambda r: -(r["po"] or 0))}


# ---------------------------------------------------------------- Odds (centsports)
def odds(session: Session, d: date, market: str, snapshot_id: int | None = None) -> dict:
    teams = _teams(session)
    snaps = list(session.scalars(select(OddsSnapshot).where(OddsSnapshot.odds_date == d,
                                                           OddsSnapshot.market == market)
                                 .order_by(OddsSnapshot.fetched_at.desc(), OddsSnapshot.id.desc())))
    snap = next((s for s in snaps if s.id == snapshot_id), snaps[0] if snaps else None)
    prev = None
    if snap is not None:
        i = snaps.index(snap)
        prev = snaps[i + 1] if i + 1 < len(snaps) else None
    prev_lines = {ln.team_id: ln for ln in prev.lines} if prev else {}
    rows = []
    games = {g.id: g for g in session.scalars(select(Game).where(Game.game_date == d))}
    for ln in snap.lines if snap else []:
        g = games.get(ln.game_id)
        opp = ""
        if g:
            other = g.home_id if ln.team_id == g.visitor_id else g.visitor_id
            opp = ("@ " if ln.team_id == g.visitor_id else "vs ") + teams[other].full_name
        p = prev_lines.get(ln.team_id)
        move = None
        if p and p.moneyline is not None and ln.moneyline is not None and p.moneyline != ln.moneyline:
            move = ln.moneyline - p.moneyline
        rows.append({"id": ln.id, "time": ln.start_time_text or "", "team": teams[ln.team_id].full_name,
                     "opp": opp or "(no scheduled game)", "spread": fmt_line(ln.spread_line, ln.spread_price, True),
                     "ml": ln.moneyline, "move": move, "total": fmt_line(ln.total_line, ln.total_price, False),
                     "gid": ln.game_id or 0})
    cols = [_c("time", "Time", "text"), _c("team", "Team", "text"), _c("opp", "Opponent", "text"),
            _c("spread", "Spread" if market == "game" else "1P spread", "text"),
            _c("ml", "Moneyline", "odds"), _c("move", "Move since last", "odds"),
            _c("total", "Total" if market == "game" else "1P total", "text")]
    hist = [{"id": s.id, "at": s.fetched_at.isoformat(timespec="minutes"), "n": len(s.lines)} for s in snaps]
    name = "full game" if market == "game" else "1st period"
    return {"key": "odds", "title": "Odds", "market": market, "date": d.isoformat(), "history": hist,
            "snapshot": snap.id if snap else None,
            "sub": (f"centsports.com {name} lines for {d.isoformat()}, captured "
                    f"{snap.fetched_at.isoformat(timespec='minutes').replace('T', ' ')}. "
                    f"{len(snaps)} capture{'s' if len(snaps) != 1 else ''} stored for this day."
                    if snap else f"No {name} odds stored for {d.isoformat()}."),
            "columns": cols, "rows": rows}


# ---------------------------------------------------------------- Teams (registry, editable)
def teams_tab(session: Session) -> dict:
    rows = []
    for t in session.scalars(select(Team).order_by(Team.full_name)):
        aliases = sorted({f"{a.source}: {a.alias}" for a in t.aliases})
        rows.append({"id": t.id, "team": t.full_name, "abbrev": t.abbrev, "nhl": t.nhl_abbrev,
                     "div": t.division, "aliases": aliases, "na": len(aliases)})
    cols = [_c("team", "Team", "text"), _c("abbrev", "covers code", "text", e="text"),
            _c("nhl", "NHL code", "text", e="text"),
            _c("div", "Division", "text", e="select", opts=DIVISIONS), _c("na", "Aliases")]
    return {"key": "teams", "title": "Teams", "columns": cols, "rows": rows,
            "sub": "How each site spells every team. Edit a code or division, or add an alias when a site "
                   "renames a team. Changes are saved and used by the next update."}


def edit_team(session: Session, team_id: int, field: str, value) -> None:
    t = session.get(Team, team_id)
    if t is None:
        raise KeyError(team_id)
    if field == "div":
        if value not in DIVISIONS:
            raise ValueError(f"division must be one of {', '.join(DIVISIONS)}")
        t.division = value
    elif field in ("abbrev", "nhl"):
        v = (str(value or "").strip().upper()) or None
        setattr(t, "abbrev" if field == "abbrev" else "nhl_abbrev", v)
        if v:
            from nhl.teams.resolver import add_alias
            add_alias(session, "covers" if field == "abbrev" else "nhl_abbrev", v, t)
    else:
        raise ValueError(f"{field} is not editable")


def add_team_alias(session: Session, team_id: int, source: str, alias: str) -> None:
    from nhl.teams.resolver import add_alias
    t = session.get(Team, team_id)
    if t is None or not source.strip() or not alias.strip():
        raise ValueError("team, source and alias are required")
    from nhl.teams.resolver import normalize
    clash = session.scalar(select(TeamAlias).where(TeamAlias.source == source.strip(),
                                                   TeamAlias.normalized == normalize(alias)))
    if clash and clash.team_id != team_id:
        raise ValueError(f"'{alias}' already means {clash.team.full_name} for {source}")
    add_alias(session, source.strip(), alias.strip(), t)


def remove_team_alias(session: Session, team_id: int, source: str, alias: str) -> int:
    res = session.execute(delete(TeamAlias).where(TeamAlias.team_id == team_id, TeamAlias.source == source,
                                                  TeamAlias.alias == alias))
    return res.rowcount or 0


# ---------------------------------------------------------------- Schedule (week view, add a game)
def schedule(session: Session, d: date) -> dict:
    start = d - timedelta(days=d.weekday())
    end = start + timedelta(days=6)
    teams = _teams(session)
    p1 = {(tg.game_date, tg.team_id): tg for tg in session.scalars(
        select(TeamGame).where(TeamGame.game_date.between(start, end)))}
    plays = {p.game_id for p in session.scalars(select(Play).where(Play.game_date.between(start, end)))}
    rows = []
    for g in session.scalars(select(Game).where(Game.game_date.between(start, end))
                             .order_by(Game.game_date, Game.start_time, Game.import_seq)):
        tg = p1.get((g.game_date, g.home_id))
        rows.append({"id": g.id, "date": g.game_date.isoformat(),
                     "time": g.start_time.strftime("%-I:%M %p") if g.start_time else "",
                     "v": teams[g.visitor_id].full_name, "h": teams[g.home_id].full_name,
                     "p1": (f"{tg.ga_p1}-{tg.gf_p1}" if tg else ""),
                     "res": (f"{tg.ga}-{tg.gf}" if tg else ""), "play": g.id in plays,
                     "src": "nhl.com" if g.source_game_id else "workbook/manual"})
    cols = [_c("date", "Date", "date"), _c("time", "Time (ET)", "text"), _c("v", "Visitor", "text"),
            _c("h", "Home", "text"), _c("p1", "1P score", "text"), _c("res", "Final", "text"),
            _c("play", "OVER 1.5 play", "bool"), _c("src", "Source", "text")]
    return {"key": "schedule", "title": "Schedule", "start": start.isoformat(), "end": end.isoformat(),
            "sub": f"Week of {start.isoformat()} to {end.isoformat()}: {len(rows)} games. Scores are visitor-home.",
            "teams": sorted(t.full_name for t in teams.values()), "columns": cols, "rows": rows}


def add_game(session: Session, d: date, time_text: str | None, visitor: str, home: str) -> int:
    from datetime import time as dtime

    from nhl.schedule.importer import upsert_game
    by_name = {t.full_name: t for t in session.scalars(select(Team))}
    if visitor not in by_name or home not in by_name or visitor == home:
        raise ValueError("pick two different teams")
    t = dtime.fromisoformat(time_text) if time_text else None
    g = upsert_game(session, current_season_id(d), d, t, by_name[visitor].id, by_name[home].id)
    session.flush()
    return g.id


def delete_game(session: Session, game_id: int) -> None:
    g = session.get(Game, game_id)
    if g is None:
        raise KeyError(game_id)
    if session.scalar(select(Play).where(Play.game_id == game_id)):
        raise ValueError("this game has a recorded play; untick or delete the play first")
    session.execute(delete(OddsLine).where(OddsLine.game_id == game_id))
    session.delete(g)


# ---------------------------------------------------------------- Plays / P&L (editable)
def plays_rows(session: Session) -> list[dict]:
    teams = _teams(session)
    out = []
    for p in session.scalars(select(Play).order_by(Play.game_date.desc(), Play.pct.desc())):
        g = session.get(Game, p.game_id)
        out.append({"id": p.id, "date": p.game_date.isoformat(),
                    "matchup": f"{teams[g.visitor_id].full_name} @ {teams[g.home_id].full_name}",
                    "pct": p.pct, "price": p.price, "stake": p.stake, "taken": p.taken, "status": p.status,
                    "p1g": p.p1_goals, "units": p.units, "note": p.note or ""})
    return out


def plays(session: Session) -> dict:
    from nhl.plays.service import totals
    rows = plays_rows(session)
    run, curve = 0.0, []
    for r in sorted(rows, key=lambda r: (r["date"], r["id"])):
        if r["taken"] and r["units"] is not None:
            run += r["units"]
            curve.append({"date": r["date"], "units": round(run, 2)})
    cols = [_c("date", "Date", "date"), _c("matchup", "Game", "text"), _c("pct", "% chance 1P over", "pct"),
            _c("taken", "Taken", "bool", e="bool"), _c("price", "Price", "odds", e="int"),
            _c("stake", "Stake (u)", "num2", e="num"),
            _c("status", "Result", "text", e="select", opts=["pending", "won", "lost", "push"]),
            _c("p1g", "1P goals"), _c("units", "Units", "num2"), _c("note", "Note", "text", e="text")]
    return {"key": "plays", "title": "Plays & P/L", "totals": totals(session), "curve": curve,
            "sub": "Every OVER 1.5 signal is recorded on its day and settled from nhl.com 1st-period scores. "
                   "1 unit at the captured 1P over price, or -110 when none was captured. Untick plays you "
                   "did not make; edit price, stake or result and the P/L follows.",
            "columns": cols, "rows": rows}


def edit_play(session: Session, play_id: int, field: str, value) -> None:
    from nhl.plays.service import payout
    p = session.get(Play, play_id)
    if p is None:
        raise KeyError(play_id)
    if field == "taken":
        p.taken = bool(value)
    elif field == "price":
        v = None if value in (None, "") else int(value)
        if v is not None and -100 < v < 100:
            raise ValueError("American odds are <= -100 or >= +100")
        p.price = v
    elif field == "stake":
        v = float(value)
        if v <= 0:
            raise ValueError("stake must be positive")
        p.stake = v
    elif field == "note":
        p.note = str(value or "")[:500] or None
    elif field == "status":
        if value not in ("pending", "won", "lost", "push"):
            raise ValueError("result must be pending, won, lost or push")
        p.status = value
        p.settled_at = None if value == "pending" else (p.settled_at or datetime.now())
    else:
        raise ValueError(f"{field} is not editable")
    p.units = (None if p.status == "pending" else payout(p.price, p.stake) if p.status == "won"
               else -p.stake if p.status == "lost" else 0.0)


def seasons(session: Session) -> list[str]:
    return sorted({s for s in session.scalars(select(TeamPeriodStats.season_id).distinct())}, reverse=True)
