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
| A10 | Profit/Loss is not built. | The sheet has only a placeholder; FEAT-008 needs your answers. | FEAT-008 |

## About the build
| # | Assumption | Note |
|---|---|---|
| B1 | Python 3.12+ (tested on 3.13), SQLite, FastAPI, vanilla JS page. | Per your platform choice. The spec said Jinja2 + HTMX; the page uses one HTML file with plain JavaScript instead, so the same page can run with the server or as a self-contained prototype. |
| B2 | No Alembic migrations yet; tables are created on start. | Add Alembic once the schema settles. |
| B3 | Times are Eastern, as in the Schedule tab and the odds pages. | |
| B4 | In the prototype, "Today" means 20 Mar 2025 (the workbook's snapshot) and data covers 1 Mar to 17 Apr 2025. | Real dates have no data until the live fetchers exist. |
| B5 | Refresh buttons in the prototype show a message instead of fetching. | Live fetchers (Phase B) are not built. |
| B6 | Design: rink-inspired (white ice, red goal line = threshold, blue lines between sections), Barlow Condensed + Inter. | No brand was given. |

## Not built, and why
- **Live data fetchers** (TASK-002-03, 003-03, 004-03, 005-02, 006-03) and wiring them into Daily Update (rest of 007-06). They need your answers on Q2 (schedule source) and Q6 (OK to scrape covers, centsports, evanalytics), the VBA, and network access to those sites from wherever they're built. This cloud session is blocked from nhle.com, so a fetcher written here could not be tested against the real site.
