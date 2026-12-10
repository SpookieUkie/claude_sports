# Product Context: NHL Goals by Period

**Source documentation:** `source/NHL_Goals_by_Period_Sheet_2024-2025.xlsx`, provided by Curtis on 2026-12-10.
Each tab is also exported as CSV in `source/csv/`, and the Summary tab's computed values for 2025-03-20 are in `source/summary_2025-03-20_expected.json` (the reference fixture for the calculation engine).

This document is the team's analysis of how the workbook is put together. It is the single source of truth for product facts. Anything not stated here, or decided by Curtis in `work/DECISIONS.md`, is a `[NEEDS INPUT]` question.

> **VBA status: missing.** The file is `.xlsx`, which cannot hold macros. Five buttons survive on the Summary tab (*Daily Update*, *Refresh Odds*, *−*, *Today*, *+*) but their code is gone. Curtis says the VBA lists every site the services call. Requested: the `.xlsm` file or exported `.bas` modules. Until then, macro behaviour below is **inferred** from button labels, sheet layout and source URLs, and marked *(inferred)*.

---

## 1. What the product is

A daily NHL betting-research sheet focused on **first-period (1P) scoring**. For a chosen date it lists every game, pulls the odds (full game and 1st period), each team's season and home/road scoring by period, recent form, and 1st-period over/under records, then computes a projected 1P total and flags games where the **1P over 1.5 goals** looks likely (`PLAY? = "OVER 1.5"`).

Season in the file: **2024-25 regular season** (`gameType=2`). Snapshot date in the file: **Thursday 2025-03-20**.

## 2. Tabs at a glance

| # | Tab | Role | Filled by | Source site |
|---|---|---|---|---|
| 1 | **Summary** | Daily dashboard: games for a date + all metrics + PLAY? signal | Formulas, 5 buttons | (reads every other tab) |
| 2 | **NHL Matchups** | Team form: season, home/away, last 5, streaks | Excel web query `matchups-classic` (connection "NHL Matchups") | `https://www.covers.com/sport/hockey/nhl/printsheet` (HTML table 4) |
| 3 | **Goals by Period** | Season goals for/against by period, all games | Paste *(inferred: macro)* | `https://www.nhl.com/stats/teams?report=goalsbyperiod&reportType=season&…&gameType=2` |
| 4 | **Goals by Period V** | Same, road games only, + avg 1P GF/GA | Paste + 2 formula cols | same, `homeRoad=R` |
| 5 | **Goals by Period H** | Same, home games only, + avg 1P GF/GA | Paste + 2 formula cols | same, `homeRoad=H` |
| 6 | **ATS- 1st P** | 1P over/under record per team, all games | Paste | `https://evanalytics.com/nhl/stats/1p-total` |
| 7 | **H ATS - 1P** | Same, home games | Paste | evanalytics (home filter) |
| 8 | **V ATS - 1P** | Same, road games | Paste | evanalytics (road filter) |
| 9 | **Odds** | Full-game spread / moneyline / total per team | Paste *(inferred: "Refresh Odds" macro)* | `https://www.centsports.com/nhl/picks/full-game` |
| 10 | **Odds 1P** | 1st-period spread / moneyline / total per team | Paste | `https://www.centsports.com/nhl/picks/first-period` |
| 11 | **Teams** | Team name mapping between every source | Manual | — |
| 12 | **Schedule** | Full season schedule (date, visitor, home, time) | Manual / import | (unknown) `[NEEDS INPUT]` |

Other names in **Teams** headers suggest sources used in earlier versions: *Vegas Insider* (odds) and *Odds Shark* (power rankings). They are not referenced by any formula today.

## 3. Data flow

```mermaid
flowchart LR
  subgraph Sources
    COV[covers.com printsheet]
    NHL[nhl.com stats: goals by period all / H / R]
    EVA[evanalytics 1p-total all / H / V]
    CEN[centsports full-game + first-period]
  end
  COV -->|web query| MU[NHL Matchups]
  NHL --> GBP[Goals by Period] & GBPV[Goals by Period V] & GBPH[Goals by Period H]
  EVA --> ATS[ATS- 1st P] & HATS[H ATS - 1P] & VATS[V ATS - 1P]
  CEN --> OD[Odds] & OD1[Odds 1P]
  TM[Teams] -.name mapping.-> MU
  SCH[Schedule] --> SUM[Summary]
  MU & GBP & GBPV & GBPH & ATS & OD & OD1 --> SUM
```

`H ATS - 1P` and `V ATS - 1P` are **not read by any formula** (the Summary uses only the all-games `ATS- 1st P`). Their AutoFilter ranges are `#REF!`.

## 4. Tab details

### 4.1 Summary (dashboard)

**Controls:** `B2` = the date being viewed. Buttons *−* / *Today* / *+* change `B2` *(inferred)*. *Daily Update* refreshes the stat tabs and *Refresh Odds* refreshes the odds tabs *(inferred)*. `B38`/`C38` "last update" timestamp (stale: 2022-04-26). `M1:M2` "Total Unit Profit/Loss" = 0 and a "Profit/Loss Chart" label at `M4` with no chart data: **P/L tracking is a placeholder** `[NEEDS INPUT]`.

**Game list:** rows 8–37 hold up to **15 games**, two rows per game: visitor on the even row, home on the odd row. `B` uses an array formula: the *n*-th row in `Schedule` whose date equals `B2`, column 2 (visitor) or 3 (home). `C` shows `@` on the visitor row.

**Column groups (row 7 headers):**

| Group | Col | Header | Formula (per team row unless noted) |
|---|---|---|---|
| ODDS | D | Game m/l | Odds!C (moneyline) matched on team name; **only when `B2 = TODAY()`** |
| | E | Game O-U | Odds!F "Total Trim" (number before the space in the total, read from the row *below* the team), only when `B2 = TODAY()`; shows on visitor row |
| | F | 1st P M/L | 'Odds 1P'!C, only when `B2 = TODAY()` |
| | G | 1st P Spread | 'Odds 1P'!B, only when `B2 = TODAY()` |
| | H | 1st P O-U | 'Odds 1P'!D, only when `B2 = TODAY()` |
| RECORD | I–L | GP, W, L, OT | 'Goals by Period' D, E, F, H |
| GOALS/GAME | M, N | GF per gm, GA per gm | 'NHL Matchups' G (GFA), H (GAA) matched on full team name (col Z) |
| | O, P | PP GF, SH GF | 'Goals by Period' L, M |
| | Q, R | GF, GA | 'Goals by Period' N, S |
| FIRST PERIOD | S, T | GF in P1, GA in P1 | 'Goals by Period' O, T |
| | U | AVG Goals Scored 1P | `S / I` |
| | V | AVG Goals Allowed 1P | `T / I` |
| | W, X | Away/Home GF P1, GA P1 | Visitor row: 'Goals by Period **V**' X, Y. Home row: 'Goals by Period **H**' X, Y |
| | Y, Z | # Games OV / UN 1st P | 'ATS- 1st P' D (Over), E (Under) |
| | AA, AB | % Games 1P OVER / UNDER | `Y / I`, `Z / I` |
| | AC | % Chance 1P Over *(per game, merged)* | `AVERAGE(AA visitor, AA home)` |
| | AD | Proj Total 1st P *(per game)* | `(S_v+S_h)/(I_v+I_h) + (T_v+T_h)/(I_v+I_h)` |
| STREAKS | AE, AF | Streak SU, Streak O-U | 'NHL Matchups' W, X |
| | AG | Game Proj Total *(per game)* | `(Q_v+Q_h)/(I_v+I_h) + (R_v+R_h)/(I_v+I_h)` |
| SIGNAL | AH | **PLAY?** *(per game)* | `"OVER 1.5"` if `AC > 58%`, else blank |

Every lookup is wrapped in `IFERROR(…,"")`, so a missing match shows **blank**, not an error.

**Formatting:** colour scales on Q–AG (rows 8–37); red if `M2 < 0`. Two conditional formats reference `#REF!` (broken).

### 4.2 NHL Matchups (covers.com)
Web query, overwrite-on-refresh. Row 1 = date banner ("Thursday, Mar 20 …"). Rows 4–31: one row per team with covers abbreviations (`WIN`, `CLB`, `NAS`, `CAL`, `MON`, `UTAH`, …). Columns: Season W/L/OL/SL/GFA/GAA/PP%/PK% (C–J), Home/Away W/L/OL/SL/GFA/GAA (K–P), Last 5 W/L/OL/SL/GFA/GAA (Q–V), Streaks SU / O-U (W–X). Col **Z** maps abbreviation → full name via `Teams!J → Teams!B`. Rows 70–96 hold an unused helper (strip the first word of col A and map via `Teams!E → Teams!H`).
Only teams playing that day appear (28 of 32 on 2025-03-20). Home/Away columns are the team's record **in the venue it plays today** *(inferred from covers' printsheet layout)*.

### 4.3 Goals by Period / V / H (nhl.com)
32 teams, columns: Rank, Team, Season, GP, W, L, T, OT, P, P%, EV GF, PP GF, SH GF, GF, GF in P1/P2/P3/OT, GA, GA in P1/P2/P3/OT. V and H add `X = GF P1 / GP` and `Y = GA P1 / GP`. Source link stored in `Y1`/`Z1`. The all-games link has `seasonFrom=20232024&seasonTo=20222023` (stale) while the data is 2024-25.

### 4.4 ATS- 1st P / H / V (evanalytics)
32 teams: Season, Season Type, Team, Over, Under, Push, Over Units, Under Units, Over ROI, Under ROI. How the H/V variants are filtered on the site is unknown `[NEEDS INPUT]`.

### 4.5 Odds / Odds 1P (centsports)
Pasted page blocks of 6 rows per game: header row (`7:07 PM EDT | SPREAD | MONEYLINE | TOTAL`), visitor row (`team | "+1.5 (-170)" | 152 | …`), a total line (`"5.5 (+112)"`), home row, total line, blank. `A2` holds the date the odds are for. The word `arrow` is page debris. `Odds!F` ("Total Trim") takes the number before the space from the *next* row. In the file, **Odds 1P is dated 2025-03-11 while Summary shows 2025-03-20**, so 1P odds on the Summary are stale; and `Odds 1P` C75:D76 contain `#REF!`.

### 4.6 Teams
32 rows: #, Full Team Name, Schedule Name, Division, NHL.com Name, (F unlabelled), Odds – Vegas Insider Name, Schedule Name 2, Power Rank – Odds Shark, SHORT (covers code), Standings (code+name). Some rows are outdated (Utah row still says *Coyotes / Arizona*; Vegas and Seattle have no division).

### 4.7 Schedule
1,312 games from 2024-04-13 to 2025-04-17 (title says "2023-2024"). Columns Date, Visiting Team, Home Team, Time (ET); E/F "Series Games Road/Home" are empty (playoff placeholder). Named range `matchups_classic_1` = A2:D1232.

## 5. Known defects found in the workbook

| # | Defect | Effect |
|---|---|---|
| D1 | `Montréal Canadiens` (nhl.com, with accent) vs `Montreal Canadiens` (Schedule, evanalytics) | Montreal's record and goals columns are blank on the Summary (see fixture row 18) |
| D2 | Odds 1P dated 2025-03-11, Summary dated 2025-03-20 | Stale 1P odds shown as current |
| D3 | Odds only show when `B2 = TODAY()` | Past/future dates never show odds; history not kept |
| D4 | Fixed 15-game / 151-odds-row / 95-matchup-row ranges | Silently drops data on bigger slates |
| D5 | `#REF!` in conditional formats, AutoFilters and Odds 1P | Broken formatting/filters |
| D6 | Stale "last update" (2022) and stale source URLs | No trust in freshness |
| D7 | P/L tracking shows 0 with no data | Feature not built |
| D8 | Teams sheet partly outdated (Utah, divisions) | Mapping errors |

## 6. Business rules captured from formulas

- **BR-1** 1P over % for a team = 1P overs ÷ games played (`ATS Over / GP`). Pushes are ignored; the denominator is GP from nhl.com, not overs+unders+pushes.
- **BR-2** % chance 1P over for a game = mean of both teams' 1P over %.
- **BR-3** Projected 1P total = combined 1P goals for + combined 1P goals against, each divided by combined GP.
- **BR-4** Projected game total = same with full-game GF and GA.
- **BR-5** Signal: `PLAY? = "OVER 1.5"` when % chance 1P over **> 58%** (strictly greater).
- **BR-6** Venue split: visitor uses road stats, home uses home stats (columns W/X).
- **BR-7** Odds are shown only for today's date.

## 7. Open questions for Curtis

1. `[NEEDS INPUT]` The VBA (`.xlsm` or exported modules): exact refresh steps, any other sites, and what the buttons do.
2. `[NEEDS INPUT]` Where does the Schedule come from?
3. `[NEEDS INPUT]` Should the 58% threshold, and the "OVER 1.5" line, be configurable? Any other signals (e.g. UNDER, game totals)?
4. `[NEEDS INPUT]` Profit/Loss: how are bets and units recorded and settled?
5. `[NEEDS INPUT]` Should odds and stats be kept historically (so past dates show what was known that day)?
6. `[NEEDS INPUT]` Is scraping covers, centsports and evanalytics acceptable to you given their terms of use, or should we prefer official/paid APIs where they exist?
7. `[NEEDS INPUT]` How do the evanalytics home/road (H/V ATS) views get filtered, and should the Summary use them?
8. `[NEEDS INPUT]` Who uses this, and where: just you on a desktop, or shared / mobile?
