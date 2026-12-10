"""FastAPI app: the Daily Summary dashboard (TASK-007-05) and refresh actions (TASK-007-06)."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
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

    return app


app = create_app()
