---
id: FEAT-007
type: design
status: in-review
owner: ux-designer
updated: 2026-12-10
---
# Design: FEAT-007 Daily summary

## User flow
```mermaid
flowchart TD
  A[Open dashboard] --> B[Summary for today]
  B -->|- / + / date picker| B
  B -->|Daily Update| C[Refresh all sources] --> D{All OK?}
  D -->|yes| B
  D -->|some failed| E[Strip shows failures; old data kept] --> B
  B -->|Refresh Odds| F[Refresh odds] --> B
```

## Screens

### SCR-007-01: Daily summary
- **Purpose:** the workbook's Summary tab, for one date.
- **Supports:** REQ-007-01 … 07, 09, 11.
- **Layout:**
```
+--------------------------------------------------------------------------------------------+
| NHL 1st Period    [ - ] [ Today ] [ + ]  Thu 20 Mar 2025 [📅]     [Refresh Odds] [Daily Update] |
| Freshness: Schedule 08:00 · Goals 08:01 · 1P O/U 08:01 · Form 08:02 · Odds 14:05 · 1P odds missing |
+--------------------------------------------------------------------------------------------+
| GAME                 | ODDS                        | RECORD     | GOALS/GAME            | FIRST PERIOD ...                         | STREAKS | PROJ | PLAY?    |
|                      | ML  O-U  1P ML 1P Spr 1P O-U| GP W  L OT | GF/g GA/g PP SH GF GA | P1F P1A AvgF AvgA VenF VenA OV UN %OV %UN | SU  O-U | 1P  G| (per game)|
| Colorado Avalanche @ | -116  6  ...                | 69 41 25 3 | ...                                                         | L1  U1 |1.72 5.98|        |
| Ottawa Senators      | 103                         | ...                                                                                       |
| (game separator) …                                                                                                              |
+--------------------------------------------------------------------------------------------+
```
- Per-game cells (% Chance 1P Over, Proj 1P, Game Proj, PLAY?) span both team rows, as in the workbook's merged cells.
- **Colour scales** (as workbook, Q8–AG): 3-colour scale red → white → green per column, computed over the visible slate.
- **PLAY? cell:** `OVER 1.5` as a green pill; blank otherwise.
- **States:**
  | State | What the user sees |
  |---|---|
  | Loading | Table skeleton rows |
  | No games | "No NHL games on Thu 20 Mar 2025." with − / + still active |
  | Missing data | Blank cell + ⚠ on the team name; tooltip "No goals-by-period stats for Montreal Canadiens" |
  | Stale odds | Odds columns greyed, tooltip "Odds from 9 h ago" |
  | Error loading | "Couldn't load the summary. Try again." with Retry |
- **Accessibility:** colour scales also expose the value as text; buttons keyboard-reachable; table has column headers with scope.

### SCR-007-02: Refresh result (freshness strip + toast)
- **Supports:** REQ-007-10, 12.
- Running: buttons disabled, strip shows "Updating schedule… goals… 1P O/U… form… odds…".
- Done: toast "Updated 5 of 5 sources" or "Updated 4 of 5. Odds failed: couldn't reach centsports. Showing odds from 09:00."

## Copy
All copy above is placeholder `[COPY]` except column headers, which match the workbook exactly.
