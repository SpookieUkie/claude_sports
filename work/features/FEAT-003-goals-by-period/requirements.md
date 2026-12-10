---
id: FEAT-003
type: requirements
status: in-review
owner: business-analyst
updated: 2026-12-10
brief: ./brief.md
---
# Requirements: FEAT-003 Goals by period

### REQ-003-01: Store team period stats
The system shall store, per (season, split ∈ {all, home, road}, team): GP, W, L, OT, P, P%, EV GF, PP GF, SH GF, GF, GF P1, GF P2, GF P3, GF OT, GA, GA P1, GA P2, GA P3, GA OT, fetched_at, source_url.

### REQ-003-02: Derived 1P averages
The system shall compute `avg_gf_p1 = GF P1 / GP` and `avg_ga_p1 = GA P1 / GP` for every split (workbook V/H cols X, Y).
- Given Dallas Stars road (GP 32, GF P1 36, GA P1 28), Then 1.125 and 0.875.
- Given GP = 0, Then both are empty, not an error.

### REQ-003-03: Fetch from nhl.com stats
The system shall fetch the three splits for the configured season, regular season only (`gameType=2`), resolving team names via FEAT-001 (source `nhl_stats`).
- Given "Montréal Canadiens", Then it is stored against Montreal (defect D1 fixed).

### REQ-003-04: Workbook import
The system shall import the three tabs from `source/csv/Goals_by_Period*.csv` (used for tests and backfill).
- Given import, Then Buffalo Sabres (all) has GP 66, GF 206, GF P1 75, GA P1 57.

### REQ-003-05: Atomic refresh
A refresh replaces a split only if all 32 teams were fetched and resolved; otherwise the previous data stays and the error is reported.

## Open questions
None blocking.
