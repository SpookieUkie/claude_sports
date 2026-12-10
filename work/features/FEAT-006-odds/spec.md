---
id: FEAT-006
type: spec
status: in-review
owner: spec-ticket-creator
updated: 2026-12-10
mode: greenfield
---
# Spec: FEAT-006 Odds

## Behaviour
- Model `odds_snapshot(id, odds_date, market, fetched_at, source_url)` and `odds_line(snapshot_id, team_id, game_id nullable, start_time_text, spread_line, spread_price, moneyline, total_line, total_price)`.
- `parse_odds_rows(rows: list[list[str]]) -> list[OddsLine]` implements REQ-006-02 on a row grid, so the same parser serves the workbook CSVs and the scraped page (the page is first converted to the same grid: one row per visual line).
- Odds parsing regex: `^(?P<line>[+-]?\d+(\.\d+)?) \((?P<price>[+-]\d+)\)$`.
- Game matching: link each line to today's `game` by team via FEAT-002; unmatched lines kept with `game_id = null` and reported.
- `odds_for_game(date, game)` returns REQ-006-04 values from the latest snapshot per market for that exact date.
- Staleness limit from config `ODDS_STALE_HOURS=6`.

## Test strategy
Parser on both CSVs; summary values compared with the fixture's D/E columns for the 14 games; a recorded page per market for the fetcher.

## Tasks
| Task | Title | Depends on | REQs | SCRs |
|---|---|---|---|---|
| TASK-006-01 | Odds models + grid parser | 001-03 | REQ-006-01, 02 | – |
| TASK-006-02 | Workbook odds import + game matching | 006-01, 002-01 | REQ-006-01 | – |
| TASK-006-03 | centsports fetch (both markets) | 006-01 | REQ-006-03 | – |
| TASK-006-04 | Odds-for-game query + staleness | 006-02 | REQ-006-04, 05 | – |

## Coverage
| ID | Tasks |
|---|---|
| REQ-006-01 | 01, 02 |
| REQ-006-02 | 01 |
| REQ-006-03 | 03 |
| REQ-006-04 | 04 |
| REQ-006-05 | 04 |

## Risks
Page layout; Q6.
