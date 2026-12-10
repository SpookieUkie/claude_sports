---
id: FEAT-007
type: requirements
status: in-review
owner: business-analyst
updated: 2026-12-10
brief: ./brief.md
---
# Requirements: FEAT-007 Daily summary

Notation: for a game, `v` = visitor, `h` = home. Per-team metrics apply to each row.

### REQ-007-01: Game list
For the selected date, list every game (no 15-game cap, D4) in schedule order (FEAT-002), visitor row first with `@`, then home row.

### REQ-007-02: Per-team record and goals
Per team: GP, W, L, OT (goals-by-period, all); GF per gm, GA per gm (form GFA/GAA, FEAT-005); PP GF, SH GF, GF, GA (goals-by-period, all).
- Given 2025-03-20 Colorado, Then 69, 41, 25, 3, 3.3, 2.86, 47, 5, 228, 197.

### REQ-007-03: Per-team first-period metrics
- `S` GF in P1, `T` GA in P1 (all split)
- `U = S / GP`, `V = T / GP`
- `W, X` = avg GF P1 and avg GA P1 from the **road** split for the visitor and the **home** split for the home team (BR-6)
- `Y, Z` = 1P overs, unders (FEAT-004 all); `AA = Y / GP`, `AB = Z / GP` (BR-1)
- Given Colorado (visitor): S 59, T 67, U 0.855, V 0.971, W 0.839, X 0.935, Y 34, Z 35, AA 0.493, AB 0.507.

### REQ-007-04: Per-game projections
- `% Chance 1P Over = mean(AA_v, AA_h)` (BR-2)
- `Proj Total 1st P = (S_v+S_h)/(GP_v+GP_h) + (T_v+T_h)/(GP_v+GP_h)` (BR-3)
- `Game Proj Total = (GF_v+GF_h)/(GP_v+GP_h) + (GA_v+GA_h)/(GP_v+GP_h)` (BR-4)
- Given Colorado @ Ottawa, Then 0.463, 1.721, 5.978.

### REQ-007-05: PLAY? signal
`PLAY? = "OVER 1.5"` when % Chance 1P Over > threshold (default 0.58, strictly greater), else blank (BR-5).
- Given Philadelphia @ Washington (0.584), Then `OVER 1.5`; Given Toronto @ NY Rangers (0.547), Then blank.

### REQ-007-06: Odds columns
Per team: Game m/l; per game: Game O-U line; per team: 1P M/L, 1P spread, 1P O-U (FEAT-006 REQ-006-04). Shown for any date with stored odds for that date (replaces "only today", D3), each market with its fetched time.

### REQ-007-07: Streaks
Per team: Streak SU, Streak O-U (FEAT-005).

### REQ-007-08: Missing data
Any value whose inputs are missing shows blank (as the workbook's IFERROR) **and** the row shows a small "missing data" marker naming the source (new, so D1-type gaps are visible).

### REQ-007-09: Date navigation
Controls: − (previous day), Today (current date in ET), + (next day), and a date picker. Default: today.

### REQ-007-10: Daily Update
One action refreshes, in order: schedule (today ±1 day), goals by period (3 splits), 1P O/U records, matchups/form, odds; then recalculates. Reports per-source success/failure; a failed source keeps its previous data. *(Inferred from button label; confirm with VBA, Q1.)*

### REQ-007-11: Refresh Odds
Refreshes odds only (FEAT-006 REQ-006-03) and recalculates.

### REQ-007-12: Freshness
Show per source the last successful fetch time and stale flags; replaces the stale "last update" cell (D6).

### REQ-007-13: Fidelity
The calculation engine reproduces every numeric cell of `summary_2025-03-20_expected.json` to 3 decimals given the workbook's inputs, except: Montreal rows (now filled, D1) and 1P odds cols (now blank for 2025-03-20, D2).

## Non-functional
- Page loads in under 2 s for a 16-game slate on a laptop.
- Works on desktop browsers; mobile layout `[NEEDS INPUT]` (Q8).

## Open questions
- [NEEDS INPUT] Q1, Q3, Q8.
