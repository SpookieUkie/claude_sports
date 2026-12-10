---
id: FEAT-001
type: spec
status: in-review
owner: spec-ticket-creator
updated: 2026-12-10
mode: greenfield
---
# Spec: FEAT-001 Teams reference & foundation

## Overview
Create the application skeleton and the team registry every ingest component uses to turn source names into team ids.

## Technical approach (pending ADR-001)
Assumes the recommended platform: **Python 3.12, SQLite (SQLAlchemy + Alembic), FastAPI, pytest, httpx, BeautifulSoup**. Layout:
```
src/nhl/
  config.py      db.py      models/      teams/resolver.py
  ingest/<source>.py   calc/   web/   cli.py
tests/  (fixtures read from docs/product/source/)
```
If Curtis picks another platform, only TASK-001-01 and the file paths change; the behaviour below stands.

## Behaviour
- `normalize(name)`: trim, collapse spaces, NFKD + strip accents, casefold, drop `.` (REQ-001-03).
- `resolve(source, name)`: look up `(source, normalize(name))`; else fall back to any source's alias; else record unresolved and return `None`.
- Seed reads `docs/product/source/csv/Teams.csv` rows 2–33; each non-empty value of B,C,E,F,G,H,I,J becomes an alias with source per column: B,H→`schedule`+`centsports`+`evanalytics`; C→`schedule_short`; E→`nhl_stats_short`; G→`vegas_insider`; I→`oddsshark`; J→`covers`. Also add each team's B value for `nhl_stats`, and the explicit alias "Montréal Canadiens".

## Data model
Tables `team`, `team_alias (unique source+normalized)`, `unresolved_name (unique source+name)`.

## Test strategy
Unit tests for normalize/resolve; a data test that every team name in all `source/csv/*.csv` resolves.

## Tasks
| Task | Title | Depends on | REQs | SCRs |
|---|---|---|---|---|
| TASK-001-01 | Project scaffold, config, CI | – | REQ-001-05 | – |
| TASK-001-02 | Team tables + seed from Teams tab | 01 | REQ-001-01, 02 | – |
| TASK-001-03 | Name normaliser + resolver | 02 | REQ-001-03 | – |
| TASK-001-04 | Unresolved-names report | 03 | REQ-001-04 | SCR-001-01 |

## Coverage
| ID | Tasks |
|---|---|
| REQ-001-01 | 02 |
| REQ-001-02 | 02 |
| REQ-001-03 | 03 |
| REQ-001-04 | 04 |
| REQ-001-05 | 01 |
| SCR-001-01 | 04 |

## Risks
Platform not yet chosen; divisions incomplete (non-blocking).
