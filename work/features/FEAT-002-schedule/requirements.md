---
id: FEAT-002
type: requirements
status: in-review
owner: business-analyst
updated: 2026-12-10
brief: ./brief.md
---
# Requirements: FEAT-002 Schedule

### REQ-002-01: Store games
The system shall store games: season, date (local ET), start time (ET), visitor team, home team, game type, source game id (nullable).
- Given a game is imported twice, Then it is stored once (unique on date+visitor+home).

### REQ-002-02: Import from workbook
The system shall import `source/csv/Schedule.csv` (row 3 onward).
- Given the import, Then 2025-03-20 has 14 games and the first is Colorado Avalanche @ Ottawa Senators, in sheet order.

### REQ-002-03: Games on a date
The system shall return games for a date ordered by start time, then by import order.
- Given 2025-03-20, Then the visitor/home pairs equal the 14 pairs in `summary_2025-03-20_expected.json` in the same order.
- Given a date with no games, Then an empty list (not an error).

### REQ-002-04: Refresh from online source
The system shall refresh a date range from the chosen schedule source, resolving names via FEAT-001, upserting changes (time changes, postponements).
- Given a game's time changes at the source, When refreshed, Then the stored time updates.

## Business rules
| ID | Rule | Source |
|---|---|---|
| BR-01 | Dates and times are Eastern | Schedule col D, Odds "EDT" headers |
| BR-02 | No cap on games per date (workbook capped at 15, D4) | Defect D4 |

## Open questions
- [NEEDS INPUT] Schedule source (Q2).
