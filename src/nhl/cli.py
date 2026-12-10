"""Command-line entry point: `nhl ...`."""

from __future__ import annotations

import argparse
import sys
from datetime import date

from sqlalchemy import select

from nhl import __version__
from nhl.config import load_settings
from nhl.db import init_db, make_engine, session_factory


def _session():
    settings = load_settings()
    engine = make_engine(settings.db_url)
    init_db(engine)
    return session_factory(engine)(), settings


def cmd_teams_seed(args) -> int:
    from nhl.teams.seed import seed_teams

    s, _ = _session()
    print(f"Seeded {seed_teams(s)} teams.")
    return 0


def cmd_teams_unresolved(args) -> int:
    from nhl.teams.resolver import unresolved

    s, _ = _session()
    rows = unresolved(s)
    if not rows:
        print("All team names resolve.")
        return 0
    print(f"{'SOURCE':<14}{'NAME':<28}{'SEEN':<6}FIRST SEEN")
    for r in rows:
        print(f"{r.source:<14}{r.name:<28}{r.count:<6}{r.first_seen:%Y-%m-%d %H:%M}")
    return 0


def cmd_teams_alias_add(args) -> int:
    from nhl.models.team import Team
    from nhl.teams.resolver import add_alias

    s, _ = _session()
    team = s.scalar(select(Team).where(Team.abbrev == args.team)) or s.scalar(
        select(Team).where(Team.full_name == args.team)
    )
    if team is None:
        print(f"Unknown team '{args.team}'.", file=sys.stderr)
        return 1
    add_alias(s, args.source, args.name, team)
    s.commit()
    print(f"Added alias '{args.name}' ({args.source}) for {team.full_name}.")
    return 0


def cmd_import_workbook(args) -> int:
    """Load every tab of the workbook (seed + all importers)."""
    from nhl.workbook import import_all

    s, _settings = _session()
    for line in import_all(s):
        print(line)
    return 0


def cmd_schedule_show(args) -> int:
    from nhl.schedule.query import games_on

    s, _ = _session()
    d = date.fromisoformat(args.date)
    games = games_on(s, d)
    if not games:
        print(f"No games on {d.isoformat()}.")
        return 0
    for g in games:
        t = g.start_time.strftime("%H:%M") if g.start_time else "--:--"
        print(f"{t}  {g.visitor.full_name:<24}@ {g.home.full_name}")
    return 0


def _print_steps(results) -> int:
    for r in results:
        print(f"{'OK ' if r.ok else 'ERR'}  {r.source:<16}{r.message}")
    return 0 if all(r.ok for r in results) else 2


def cmd_update(args) -> int:
    """Daily Update: run every live source (or the ones named with --only)."""
    from nhl.summary.actions import FETCHERS, _run, daily_update

    s, _ = _session()
    if args.only:
        unknown = [n for n in args.only if n not in FETCHERS]
        if unknown:
            print(f"Unknown source(s): {', '.join(unknown)}. Choose from: {', '.join(FETCHERS)}", file=sys.stderr)
            return 1
        return _print_steps(_run(s, args.only))
    return _print_steps(daily_update(s))


def cmd_odds_refresh(args) -> int:
    from nhl.summary.actions import refresh_odds

    s, _ = _session()
    return _print_steps(refresh_odds(s))


def cmd_plays_list(args) -> int:
    from nhl.plays.service import totals
    from nhl.web.tabs import plays_rows

    s, _ = _session()
    for r in plays_rows(s):
        units = "" if r["units"] is None else f"{r['units']:+.2f}u"
        print(f"{r['date']}  {r['matchup']:<34}{r['pct']:>6.1%}  {r['status']:<8}{units}")
    print(totals(s))
    return 0


def cmd_serve(args) -> int:
    import uvicorn

    uvicorn.run("nhl.web.app:app", host=args.host, port=args.port, reload=False)
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="nhl")
    p.add_argument("--version", action="version", version=f"nhl {__version__}")
    sub = p.add_subparsers(dest="cmd")

    teams = sub.add_parser("teams").add_subparsers(dest="sub")
    teams.add_parser("seed").set_defaults(func=cmd_teams_seed)
    teams.add_parser("unresolved").set_defaults(func=cmd_teams_unresolved)
    alias = teams.add_parser("alias").add_subparsers(dest="sub2")
    add = alias.add_parser("add")
    add.add_argument("source")
    add.add_argument("name")
    add.add_argument("team", help="team abbreviation (covers code) or full name")
    add.set_defaults(func=cmd_teams_alias_add)

    sub.add_parser("import-workbook", help="load all tabs from docs/product/source/csv").set_defaults(
        func=cmd_import_workbook
    )

    sched = sub.add_parser("schedule").add_subparsers(dest="sub")
    show = sched.add_parser("show")
    show.add_argument("date")
    show.set_defaults(func=cmd_schedule_show)

    upd = sub.add_parser("update", help="Daily Update: fetch every live source")
    upd.add_argument("--only", nargs="+", help="run only these sources, e.g. --only Schedule Odds")
    upd.set_defaults(func=cmd_update)
    odds = sub.add_parser("odds").add_subparsers(dest="sub")
    odds.add_parser("refresh", help="Refresh Odds: game and 1st period lines").set_defaults(func=cmd_odds_refresh)
    plays = sub.add_parser("plays").add_subparsers(dest="sub")
    plays.add_parser("list").set_defaults(func=cmd_plays_list)

    serve = sub.add_parser("serve")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8000)
    serve.set_defaults(func=cmd_serve)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if not hasattr(args, "func"):
        build_parser().print_help()
        return 0
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
