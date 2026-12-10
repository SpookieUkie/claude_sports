# Assumptions made during the overnight build (2026-12-10)

Curtis asked for every assumption to be listed. Each one is either a guess about intent (confirm or correct) or a build shortcut (fine to change later).

## About the workbook's behaviour
| # | Assumption | Why | Where it matters |
|---|---|---|---|
| A1 | **Daily Update** refreshes every source and **Refresh Odds** refreshes only odds; **−/Today/+** change the Summary date by one day. | The VBA is missing from the .xlsx; inferred from button labels. | FEAT-007 actions |
| A2 | The schedule's visitor is the "@" team on the Summary (row order: visitor, then home). | Matches Schedule columns B/C and the V/H stat lookups. | Game list |
| A3 | Season stats (goals by period, 1P over/under) are "current season to date" and apply to whatever date is viewed. | The tabs hold one season snapshot with no date. | Any date other than 20 Mar 2025 |
| A4 | Team form (covers) and odds belong to the date they were captured, and are blank on other dates instead of reused. | Fixes defects D2/D3 (stale odds shown as current). | Odds, GF/GA per gm, streaks |
| A5 | The 58% threshold stays strictly greater-than, and the signal stays "OVER 1.5". | Copied from Summary column AH. The prototype adds a slider to try other values. | PLAY? |
| A6 | % games 1P over keeps the workbook's denominator (games played, not overs + unders + pushes). | Same numbers as the workbook. | % columns, signal |
| A7 | Montreal should show stats (the sheet blanks them because of "Montréal" vs "Montreal"). | Treated as a bug, not intent. | Montreal games |
| A8 | Utah Hockey Club inherits the Arizona Coyotes names in the Teams tab. | The Teams row was never updated. | Team names |
| A9 | H ATS / V ATS tabs are stored but not used in calculations. | No formula reads them today. | 1P over/under |
| A10 | Profit/Loss is filled by a **plays tracker**: every OVER 1.5 signal is recorded on its day, 1 unit, priced at the captured 1P "O 1.5" price or -110 if none, and settled from nhl.com 1st-period scores. You can untick plays you didn't make and edit price, stake or result. | The sheet has only an empty "Total Unit Profit/Loss" cell. FEAT-008 can still replace this with your real rules. | Plays & P/L tab |
| A11 | **1st-period over/under records are computed** from nhl.com per-game lines (over when both teams' 1P goals exceed 1.5) instead of scraped from evanalytics. Units/ROI columns are left empty. | evanalytics loads its table by script and blocks automated access. On 9 Dec 2026 the computed records matched evanalytics exactly (Anaheim 22-10 all, 12-4 home, 10-6 road). | % 1P over, the signal |
| A12 | evanalytics' second and third column groups are home and away (answers Q7). | Confirmed against computed home/road records. | Away/Home 1P |
| A13 | The season follows the date: September onward is the season starting that year (Dec 2026 = 2026-27). | Live data must not mix seasons. | All live stats |
| A14 | Utah is now "Utah Mammoth" on nhl.com and centsports; both names map to the same team. Montréal's accent is matched. | Seen on the live sites 9 Dec 2026. | Team matching |
| A15 | The schedule comes from nhl.com's public schedule API (answers Q2 for now). | Most reliable source, gives start times. | Schedule |
| A16 | Scraping covers.com and centsports.com pages once per button press is acceptable (Q6). One request per page, no login, with a plain user agent. | You asked for live fetches. | Form, Odds |
| A17 | Refresh Odds also re-records plays, so a new signal picks up its 1P price. | Price capture for P/L. | Plays |
| A18 | The workbook's Teams divisions are the old ones (e.g. Southeast). The Teams tab lets you correct them; nothing calculates from divisions. | Found while building the tab. | Teams |

## About the build
| # | Assumption | Note |
|---|---|---|
| B1 | Python 3.12+ (tested on 3.13), SQLite, FastAPI, vanilla JS page. | Per your platform choice. The spec said Jinja2 + HTMX; the page uses one HTML file with plain JavaScript instead, so the same page can run with the server or as a self-contained prototype. |
| B2 | No Alembic migrations yet; tables are created on start. | Add Alembic once the schema settles. |
| B3 | Times are Eastern, as in the Schedule tab and the odds pages. | |
| B4 | In the prototype, "Today" means 20 Mar 2025 (the workbook's snapshot) and data covers 1 Mar to 17 Apr 2025. | The local app uses real dates and live data. |
| B5 | Refresh buttons in the prototype show a message; they fetch live only in the local app. Prototype edits are saved in the browser; local-app edits are saved in data/nhl.db. | A shared page can't reach the source sites. |
| B7 | The prototype's back-tested plays use season stats as of 20 Mar 2025 for every day from 1 Mar, so plays before 20 Mar see stats from the future. | The workbook holds one snapshot. | Prototype P/L only |
| B6 | Design: rink-inspired (white ice, red goal line = threshold, blue lines between sections), Barlow Condensed + Inter. | No brand was given. |

## Not built, and why
- **VBA parity**: still unknown without the .xlsm; button behaviour is inferred (A1).
- **Alembic migrations** (B2).
- **Scheduled automatic updates**: Daily Update runs when you press it or run `nhl update`.
