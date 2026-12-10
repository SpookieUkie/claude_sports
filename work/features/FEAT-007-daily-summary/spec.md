---
id: FEAT-007
type: spec
status: in-review
owner: spec-ticket-creator
updated: 2026-12-10
mode: greenfield
---
# Spec: FEAT-007 Daily summary

## Overview
Replace the Summary tab with (1) a pure calculation engine, (2) a summary service that assembles inputs from FEAT-002…006, (3) refresh actions, (4) a FastAPI + server-rendered (Jinja2 + HTMX) dashboard.

## Behaviour
- **Engine** `calc/summary.py`: pure functions over plain dataclasses, no DB access.
  - `TeamInputs(gp,w,l,ot,gfa,gaa,pp_gf,sh_gf,gf,ga,gf_p1,ga_p1,venue_avg_gf_p1,venue_avg_ga_p1,overs,unders,streak_su,streak_ou)`; any field may be None.
  - `team_metrics(t) -> TeamRow` computes U, V, AA, AB (None-safe division) (REQ-007-03).
  - `game_metrics(v, h, threshold) -> GameRow` computes % chance, proj 1P, game proj, PLAY? (REQ-007-04, 05). `AVERAGE` semantics follow Excel: mean of the non-None values; None if both None.
- **Service** `summary/service.py`: `build_summary(date) -> Summary` with games, rows, per-source freshness and missing-data markers (REQ-007-01, 02, 06, 07, 08, 12). Visitor venue split = road, home = home.
- **Actions** `summary/actions.py`: `daily_update()` and `refresh_odds()` call the FEAT-002…006 refreshers in REQ-007-10 order, each isolated in try/except, returning a per-source result list.
- **Web** `web/`: `GET /?date=YYYY-MM-DD` renders SCR-007-01; `POST /actions/daily-update`, `POST /actions/refresh-odds` return the SCR-007-02 fragment. Colour scales computed server-side per column over the slate (min→red, mid→white, max→green).
- **Config:** `PLAY_THRESHOLD=0.58`.

## Test strategy
- Golden test: build engine inputs from the workbook CSVs for 2025-03-20 and compare every numeric cell with `summary_2025-03-20_expected.json` (REQ-007-13), with the two documented exceptions asserted separately.
- Service test on a DB loaded by the workbook importers.
- Web tests with FastAPI TestClient (HTML contains expected values and states).

## Tasks
| Task | Title | Depends on | REQs | SCRs |
|---|---|---|---|---|
| TASK-007-01 | Calculation engine (team metrics) | 001-01 | REQ-007-03 | – |
| TASK-007-02 | Calculation engine (game projections + PLAY?) | 007-01 | REQ-007-04, 05 | – |
| TASK-007-03 | Golden fidelity test vs workbook | 007-02 | REQ-007-13 | – |
| TASK-007-04 | Summary service (assemble inputs, missing data, freshness) | 007-02, 002-02, 003-02, 004-02, 005-03, 006-04 | REQ-007-01, 02, 06, 07, 08, 12 | – |
| TASK-007-05 | Dashboard page + date navigation | 007-04 | REQ-007-09 | SCR-007-01 |
| TASK-007-06 | Daily Update + Refresh Odds actions | 007-04, 002-03, 003-03, 004-03, 005-02, 006-03 | REQ-007-10, 11, 12 | SCR-007-02 |

## Coverage
| ID | Tasks |
|---|---|
| REQ-007-01 | 04 |
| REQ-007-02 | 04 |
| REQ-007-03 | 01 |
| REQ-007-04 | 02 |
| REQ-007-05 | 02 |
| REQ-007-06 | 04 |
| REQ-007-07 | 04 |
| REQ-007-08 | 04, 05 |
| REQ-007-09 | 05 |
| REQ-007-10 | 06 |
| REQ-007-11 | 06 |
| REQ-007-12 | 04, 06 |
| REQ-007-13 | 03 |
| SCR-007-01 | 05 |
| SCR-007-02 | 06 |

## Risks
Button behaviour inferred (Q1); fetchers blocked on Q6 delay TASK-007-06, but 007-01…05 run on workbook-imported data.
