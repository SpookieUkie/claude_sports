---
id: FEAT-002
type: spec
status: in-review
owner: spec-ticket-creator
updated: 2026-12-10
mode: greenfield
---
# Spec: FEAT-002 Schedule

## Overview
Store the season schedule, import it from the workbook, refresh it online, and answer "games on date" for the Summary (replaces Summary col B array formulas, PRODUCT_CONTEXT §4.1).

## Behaviour
- Import: `Schedule.csv` columns A date, B visitor, C home, D time; skip rows without both teams; resolve names (FEAT-001, source `schedule`); `import_seq` = CSV row number (REQ-002-02).
- `games_on(date)`: `ORDER BY start_time, import_seq` (REQ-002-03).
- Refresh: `ScheduleSource` interface with `fetch(start, end) -> list[GameDTO]`; first implementation `NhlWebScheduleSource` (endpoint to verify; record findings in ADR-002). Upsert on (date, visitor, home); new `import_seq` after existing max.

## Data model
`game(id, season_id, game_date, start_time, visitor_id, home_id, game_type, source_game_id, import_seq, updated_at)` unique (game_date, visitor_id, home_id).

## Test strategy
Import test against Schedule.csv; ordering test against the fixture; refresh tested with a recorded HTTP response (no live calls in CI).

## Tasks
| Task | Title | Depends on | REQs | SCRs |
|---|---|---|---|---|
| TASK-002-01 | Game model + workbook import | 001-03 | REQ-002-01, 02 | – |
| TASK-002-02 | Games-on-date query + CLI | 002-01 | REQ-002-03 | SCR-002-01 |
| TASK-002-03 | Online schedule refresh | 002-01 | REQ-002-04 | – |

## Coverage
| ID | Tasks |
|---|---|
| REQ-002-01 | 01 |
| REQ-002-02 | 01 |
| REQ-002-03 | 02 |
| REQ-002-04 | 03 |
| SCR-002-01 | 02 |

## Risks
Source not confirmed (Q2): TASK-002-03 is blocked until Curtis answers or approves the proposal.
