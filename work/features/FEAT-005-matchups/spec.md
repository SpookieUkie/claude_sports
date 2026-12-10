---
id: FEAT-005
type: spec
status: in-review
owner: spec-ticket-creator
updated: 2026-12-10
mode: greenfield
---
# Spec: FEAT-005 Matchups & form

## Behaviour
- Model `team_form(form_date, team_id, season_w, season_l, season_ol, season_sl, season_gfa, season_gaa, pp_pct, pk_pct, ha_w, ha_l, ha_ol, ha_sl, ha_gfa, ha_gaa, l5_w, l5_l, l5_ol, l5_sl, l5_gfa, l5_gaa, streak_su, streak_ou, fetched_at)` PK (form_date, team_id).
- Workbook importer maps columns B–X per PRODUCT_CONTEXT §4.2. Rows 70–96 helper block is ignored.
- Fetcher parses the printsheet HTML (Excel used HTML table index 4). Save a real page under `tests/fixtures/covers/` and test against it. Banner date → `form_date`.
- `form_for(date, team)` lookup.

## Tasks
| Task | Title | Depends on | REQs | SCRs |
|---|---|---|---|---|
| TASK-005-01 | Model + workbook import | 001-03 | REQ-005-01, 02 | – |
| TASK-005-02 | covers printsheet parser + fetch | 005-01 | REQ-005-03 | – |
| TASK-005-03 | Form lookup | 005-01 | REQ-005-04 | – |

## Coverage
| ID | Tasks |
|---|---|
| REQ-005-01 | 01 |
| REQ-005-02 | 01 |
| REQ-005-03 | 02 |
| REQ-005-04 | 03 |

## Risks
Page layout changes; terms of use (Q6).
