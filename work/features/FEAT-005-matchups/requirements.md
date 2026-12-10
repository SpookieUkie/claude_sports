---
id: FEAT-005
type: requirements
status: in-review
owner: business-analyst
updated: 2026-12-10
brief: ./brief.md
---
# Requirements: FEAT-005 Matchups & form

### REQ-005-01: Store daily team form
Per (date, team): season W, L, OL, SL, GFA, GAA, PP%, PK%; home/away W, L, OL, SL, GFA, GAA; last-5 W, L, OL, SL, GFA, GAA; streak SU (e.g. `L1`); streak O/U (e.g. `O1`); fetched_at.

### REQ-005-02: Workbook import
Import `NHL_Matchups.csv` rows 4–31 for date 2025-03-20 (from the A1 banner "Thursday, Mar 20" + season).
- Given import, Then EDM = season 40-24-3-1, GFA 3.25, GAA 2.85, streak SU W3, O/U O1.
- Given "WIN", "CLB", "NAS", "UTAH", Then they resolve (source `covers`).

### REQ-005-03: Fetch from covers.com
Fetch `https://www.covers.com/sport/hockey/nhl/printsheet`, parse the team stats table, take the date from the page banner, resolve names, and store for that date (replace that date's rows atomically).

### REQ-005-04: Lookup for Summary
Return a team's form for a date; None if the team is not on that day's sheet.

## Business rules
| ID | Rule | Source |
|---|---|---|
| BR-01 | Form rows are dated; the Summary uses the row for the date shown | D3/D6 (freshness) |

## Open questions
- [NEEDS INPUT] Q6.
