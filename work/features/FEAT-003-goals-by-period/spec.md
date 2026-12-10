---
id: FEAT-003
type: spec
status: in-review
owner: spec-ticket-creator
updated: 2026-12-10
mode: greenfield
---
# Spec: FEAT-003 Goals by period

## Overview
One table and one ingest component for the three nhl.com goals-by-period tabs.

## Behaviour
- Column mapping from CSV header → field is fixed by the header names in PRODUCT_CONTEXT §4.3 (`GF in P1` → `gf_p1`, etc.); `T` ("--") is ignored.
- Split is a parameter: `all` (no filter), `home` (`homeRoad=H`), `road` (`homeRoad=R`).
- Online fetch: the nhl.com stats page is backed by a JSON stats API (community reference: github.com/Zmalski/NHL-API-Reference, `stats/rest/en/team/goalsbyperiod` with a `cayenneExp` filter on seasonId, gameTypeId and homeRoad). The engineer verifies field names against a live call and records the mapping in ADR-003. If the endpoint is unusable, fall back to parsing the page.
- Refresh is atomic per split (REQ-003-05): write into a new snapshot, swap when complete.
- Derived averages computed on read (property), not stored.

## Data model
`team_period_stats(season_id, split, team_id, gp, w, l, ot, pts, pts_pct, ev_gf, pp_gf, sh_gf, gf, gf_p1, gf_p2, gf_p3, gf_ot, ga, ga_p1, ga_p2, ga_p3, ga_ot, fetched_at, source_url)` PK (season_id, split, team_id).

## Test strategy
Importer tested against CSVs; fetcher tested with recorded JSON responses; averages unit-tested.

## Tasks
| Task | Title | Depends on | REQs | SCRs |
|---|---|---|---|---|
| TASK-003-01 | Model + workbook import (3 splits) | 001-03 | REQ-003-01, 04 | – |
| TASK-003-02 | Derived 1P averages | 003-01 | REQ-003-02 | – |
| TASK-003-03 | nhl.com fetcher with atomic refresh | 003-01 | REQ-003-03, 05 | – |

## Coverage
| ID | Tasks |
|---|---|
| REQ-003-01 | 01 |
| REQ-003-02 | 02 |
| REQ-003-03 | 03 |
| REQ-003-04 | 01 |
| REQ-003-05 | 03 |

## Risks
Undocumented API may change; recorded fixtures keep tests stable, a live smoke test is run manually.
