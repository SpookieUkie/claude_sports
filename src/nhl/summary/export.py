"""Serialise a Summary to plain JSON for the dashboard (API and static prototype)."""

from __future__ import annotations

from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from nhl.config import current_season_id
from nhl.models.ou_record import OuRecord
from nhl.models.team_form import TeamForm
from nhl.stats.ou_compute import season_label
from nhl.summary.service import Summary, TeamView, build_summary


def _r(x, n=3):
    return None if x is None else round(float(x), n)


def _team(session: Session, d: date, tv: TeamView) -> dict:
    i, r, o = tv.row.inputs, tv.row, tv.odds
    form = session.get(TeamForm, (d, tv.team_id))
    ou = session.scalar(select(OuRecord).where(OuRecord.split == "all", OuRecord.team_id == tv.team_id,
                                               OuRecord.season == season_label(current_season_id(d))))
    out = {
        "n": tv.name, "a": tv.abbrev,
        "gp": i.gp, "w": i.w, "l": i.l, "ot": i.ot, "gfa": i.gfa, "gaa": i.gaa,
        "pp": i.pp_gf, "sh": i.sh_gf, "gf": i.gf, "ga": i.ga, "s": i.gf_p1, "t": i.ga_p1,
        "u": _r(r.avg_gf_p1), "v": _r(r.avg_ga_p1), "vw": _r(i.venue_avg_gf_p1), "vx": _r(i.venue_avg_ga_p1),
        "y": i.overs, "z": i.unders, "aa": _r(r.pct_over), "ab": _r(r.pct_under),
        "su": i.streak_su, "ou": i.streak_ou,
        "ml": o.game_ml, "p1ml": o.p1_ml, "p1sp": o.p1_spread, "p1tot": o.p1_total,
        "missing": tv.missing,
    }
    if form:
        out["form"] = {
            "ha": [form.ha_w, form.ha_l, form.ha_ol, form.ha_sl], "hagf": form.ha_gfa, "haga": form.ha_gaa,
            "l5": [form.l5_w, form.l5_l, form.l5_ol, form.l5_sl], "l5gf": form.l5_gfa, "l5ga": form.l5_gaa,
            "ppp": form.pp_pct, "pkp": form.pk_pct,
        }
    if ou:
        out["roi"] = {"ou": _r(ou.over_units, 2), "uu": _r(ou.under_units, 2),
                      "or": _r(ou.over_roi, 4), "ur": _r(ou.under_roi, 4), "push": ou.pushes,
                      "src": ou.source_url}
    return out


def summary_to_dict(session: Session, s: Summary) -> dict:
    return {
        "date": s.date.isoformat(),
        "threshold": s.threshold,
        "games": [{
            "id": g.game_id, "time": g.start_time, "total": g.game_total,
            "pct": _r(g.calc.pct_chance_over, 4), "p1": _r(g.calc.proj_total_p1, 3),
            "gt": _r(g.calc.proj_total_game, 3), "play": g.calc.play,
            "v": _team(session, s.date, g.visitor), "h": _team(session, s.date, g.home),
        } for g in s.games],
        "fresh": [{"name": f.name, "at": f.fetched_at.isoformat(timespec="minutes") if f.fetched_at else None,
                   "stale": f.stale} for f in s.freshness],
    }


def export_range(session: Session, start: date, end: date) -> dict[str, dict]:
    out, d = {}, start
    while d <= end:
        s = build_summary(session, d)
        if s.games:
            out[d.isoformat()] = summary_to_dict(session, s)
        d += timedelta(days=1)
    return out
