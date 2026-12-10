---
id: ADR-002
status: accepted
owner: spec-engineer
updated: 2026-12-10
---
# ADR-002: Live data sources

## Context
The workbook's VBA (the list of sites) is missing. Sources were identified from the sheet and checked in a browser on 2026-12-09.

## Decision
| Data | Source | Module |
|---|---|---|
| Schedule | `api-web.nhle.com/v1/schedule/{date}` (JSON, 7 days per call) | `nhl.ingest.nhl_api.fetch_schedule` |
| Goals by period (all/home/road) | `api.nhle.com/stats/rest/en/team/goalsbyperiod` (JSON) | `fetch_goals_by_period` |
| Per-game 1P goals | same endpoint with `isGame=true&isAggregate=false` | `fetch_team_games` |
| Team form | `covers.com/sport/hockey/nhl/printsheet` (HTML) | `nhl.ingest.covers` |
| Odds, game and 1P | `centsports.com/nhl/picks/full-game`, `/first-period` (HTML) | `nhl.ingest.centsports` |

Each source runs in its own transaction: a failure rolls back and keeps the previous data (REQ-007-10). Goals by period only replaces a split when all 32 teams arrive.

## Consequences
HTML parsers break if covers or centsports change layout; they raise a clear "layout not recognised" error and fixture tests (`tests/ingest`) pin the expected shapes.
