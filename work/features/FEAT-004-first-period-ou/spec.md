---
id: FEAT-004
type: spec
status: in-review
owner: spec-ticket-creator
updated: 2026-12-10
mode: greenfield
---
# Spec: FEAT-004 1st-period over/under records

## Behaviour
- Model `team_1p_total_record(season, season_type, split, team_id, overs, unders, pushes, over_units, under_units, over_roi, under_roi, fetched_at, source_url)`.
- Import from the three CSVs (header names per PRODUCT_CONTEXT §4.4).
- Fetcher: inspect the evanalytics page; if it loads data from a JSON endpoint use that, otherwise parse the HTML table. Record approach and the home/road filter in ADR-004. Atomic per split.
- `pct_over(team)`, `pct_under(team)` join with FEAT-003 all-split GP; None if GP missing or 0.

## Tasks
| Task | Title | Depends on | REQs | SCRs |
|---|---|---|---|---|
| TASK-004-01 | Model + workbook import | 001-03 | REQ-004-01, 02 | – |
| TASK-004-02 | Over/under percentages | 004-01, 003-01 | REQ-004-04 | – |
| TASK-004-03 | evanalytics fetcher | 004-01 | REQ-004-03 | – |

## Coverage
| ID | Tasks |
|---|---|
| REQ-004-01 | 01 |
| REQ-004-02 | 01 |
| REQ-004-03 | 03 |
| REQ-004-04 | 02 |

## Risks
Scraping terms of use (Q6); site structure changes.
