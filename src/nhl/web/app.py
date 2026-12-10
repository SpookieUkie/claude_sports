"""FastAPI app: the Daily Summary dashboard (TASK-007-05) and refresh actions (TASK-007-06)."""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Annotated

from fastapi import Body, FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse, JSONResponse

from nhl.config import load_settings
from nhl.db import init_db, make_engine, session_factory
from nhl.summary.export import summary_to_dict
from nhl.summary.service import build_summary

PAGE = Path(__file__).parent / "static" / "summary.html"


def create_app(db_url: str | None = None) -> FastAPI:
    settings = load_settings()
    engine = make_engine(db_url or settings.db_url)
    init_db(engine)
    Session = session_factory(engine)
    app = FastAPI(title="NHL 1st Period Summary")
    app.state.db_url = db_url or settings.db_url

    @app.get("/", response_class=HTMLResponse)
    def page() -> str:
        return PAGE.read_text(encoding="utf-8")

    @app.get("/api/summary")
    def summary(date_: str | None = Query(None, alias="date"), threshold: float | None = None) -> JSONResponse:
        try:
            d = date.fromisoformat(date_) if date_ else date.today()
        except ValueError as exc:
            raise HTTPException(400, "date must be YYYY-MM-DD") from exc
        with Session() as s:
            return JSONResponse(summary_to_dict(s, build_summary(s, d, threshold=threshold)))

    @app.post("/api/actions/{action}")
    def run_action(action: str) -> JSONResponse:
        from nhl.summary.actions import daily_update, refresh_odds

        fns = {"daily-update": daily_update, "refresh-odds": refresh_odds}
        if action not in fns:
            raise HTTPException(404, "unknown action")
        with Session() as s:
            results = fns[action](s)
        return JSONResponse({"results": [r.__dict__ for r in results]})

    def _date(v: str | None) -> date:
        try:
            return date.fromisoformat(v) if v else date.today()
        except ValueError as exc:
            raise HTTPException(400, "date must be YYYY-MM-DD") from exc

    @app.get("/api/tabs/{key}")
    def tab(key: str, date_: str | None = Query(None, alias="date"), split: str = "all", market: str = "game",
            season: str | None = None, snapshot: int | None = None) -> JSONResponse:
        from nhl.config import current_season_id
        from nhl.web import tabs

        d = _date(date_)
        if split not in tabs.SPLITS or market not in ("game", "p1"):
            raise HTTPException(400, "bad split or market")
        with Session() as s:
            season_id = season or current_season_id(d)
            fns = {
                "matchups": lambda: tabs.matchups(s, d),
                "goals": lambda: tabs.goals(s, season_id, split),
                "ou": lambda: tabs.ou(s, season_id, split),
                "odds": lambda: tabs.odds(s, d, market, snapshot),
                "teams": lambda: tabs.teams_tab(s),
                "schedule": lambda: tabs.schedule(s, d),
                "plays": lambda: tabs.plays(s),
            }
            if key not in fns:
                raise HTTPException(404, "unknown tab")
            out = fns[key]()
            out["seasons"] = tabs.seasons(s)
            return JSONResponse(out)

    @app.patch("/api/tabs/{key}/{row_id}")
    def edit(key: str, row_id: int, body: Annotated[dict, Body()]) -> JSONResponse:
        from nhl.web import tabs

        fns = {"plays": tabs.edit_play, "teams": tabs.edit_team}
        if key not in fns:
            raise HTTPException(404, "this tab is read-only")
        with Session() as s:
            try:
                fns[key](s, row_id, body.get("field"), body.get("value"))
                s.commit()
            except KeyError as exc:
                raise HTTPException(404, "row not found") from exc
            except (ValueError, TypeError) as exc:
                raise HTTPException(400, str(exc)) from exc
        return JSONResponse({"ok": True})

    @app.post("/api/teams/{team_id}/aliases")
    def alias_add(team_id: int, body: Annotated[dict, Body()]) -> JSONResponse:
        from nhl.web import tabs

        with Session() as s:
            try:
                tabs.add_team_alias(s, team_id, str(body.get("source", "")), str(body.get("alias", "")))
                s.commit()
            except ValueError as exc:
                raise HTTPException(400, str(exc)) from exc
        return JSONResponse({"ok": True})

    @app.delete("/api/teams/{team_id}/aliases")
    def alias_del(team_id: int, source: str, alias: str) -> JSONResponse:
        from nhl.web import tabs

        with Session() as s:
            n = tabs.remove_team_alias(s, team_id, source, alias)
            s.commit()
        return JSONResponse({"ok": True, "removed": n})

    @app.post("/api/games")
    def game_add(body: Annotated[dict, Body()]) -> JSONResponse:
        from nhl.web import tabs

        with Session() as s:
            try:
                gid = tabs.add_game(s, _date(body.get("date")), body.get("time") or None,
                                    str(body.get("visitor", "")), str(body.get("home", "")))
                s.commit()
            except ValueError as exc:
                raise HTTPException(400, str(exc)) from exc
        return JSONResponse({"ok": True, "id": gid})

    @app.delete("/api/games/{game_id}")
    def game_del(game_id: int) -> JSONResponse:
        from nhl.web import tabs

        with Session() as s:
            try:
                tabs.delete_game(s, game_id)
                s.commit()
            except KeyError as exc:
                raise HTTPException(404, "game not found") from exc
            except ValueError as exc:
                raise HTTPException(409, str(exc)) from exc
        return JSONResponse({"ok": True})

    return app


app = create_app()
