---
type: architecture
owner: spec-engineer
updated: 2026-12-10
---
# Architecture

## Stack
Python ≥ 3.12, SQLAlchemy 2 + SQLite, FastAPI, one static HTML/JS page, pytest + ruff (ADR-001).

## Structure
```
src/nhl/
  config.py        settings from env (DB_URL, SEASON_ID, PLAY_THRESHOLD, ODDS_STALE_HOURS)
  db.py            engine, Base, init_db
  models/          team, game, period_stats, ou_record, team_form, odds
  teams/           seed (Teams tab) + resolver (every source name -> team)       FEAT-001
  schedule/        workbook import + games_on                                    FEAT-002
  stats/           goals by period import, 1P over/under import + %              FEAT-003/004
  form/            covers printsheet import + lookup                            FEAT-005
  odds/            block parser, snapshot import, odds_for_game, staleness      FEAT-006
  calc/summary.py  pure Summary formulas (TeamInputs -> TeamRow, GameRow)        FEAT-007
  summary/         service (assemble a date), export (JSON), actions (refresh)   FEAT-007
  web/             FastAPI app + static/summary.html                            FEAT-007
  workbook.py      import every tab from docs/product/source/csv
  cli.py           `nhl` command
scripts/build_prototype.py   embeds 48 days of summaries into dist/prototype.html
```

## Key flow
Source (workbook CSV today, live fetchers later) → importer → resolve team names → tables → `build_summary(date)` → engine → JSON → page.

## Conventions
- Every import resolves names through `teams.resolver.resolve`; unknown names land in `unresolved_name`.
- Odds are snapshots per date and market; nothing shows another date's odds.
- Tests read fixtures from `docs/product/source/`; the golden test is `tests/calc/test_golden_2025_03_20.py`.
