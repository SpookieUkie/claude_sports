---
id: FEAT-004
type: requirements
status: in-review
owner: business-analyst
updated: 2026-12-10
brief: ./brief.md
---
# Requirements: FEAT-004 1st-period over/under records

### REQ-004-01: Store records
Per (season, season type, split ∈ {all, home, road}, team): overs, unders, pushes, over units, under units, over ROI, under ROI, fetched_at, source_url.

### REQ-004-02: Workbook import
Import `ATS_1st_P.csv` (all), `H_ATS_1P.csv` (home), `V_ATS_1P.csv` (road).
- Given import, Then Anaheim Ducks all = 38 over / 30 under / 0 push; Boston home = 19/15/0.

### REQ-004-03: Fetch from evanalytics
Fetch `https://evanalytics.com/nhl/stats/1p-total` for each split, resolving names (source `evanalytics`), atomic per split like REQ-003-05.

### REQ-004-04: Percentages for the Summary
Expose, per team (split all): `pct_over = overs / GP` and `pct_under = unders / GP`, where GP comes from FEAT-003 (all split), **not** overs+unders+pushes (BR-1, matches workbook cols AA/AB).
- Given Colorado (overs 34, unders 35, GP 69), Then 0.493 and 0.507 (fixture row 1).

## Open questions
- [NEEDS INPUT] How the site filters home/road (Q7). TASK-004-03 imports "all" online and H/V only if the filter is found.
- [NEEDS INPUT] Should % use GP (as now) or overs+unders+pushes? Kept as workbook for v1.
