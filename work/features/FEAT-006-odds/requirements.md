---
id: FEAT-006
type: requirements
status: in-review
owner: business-analyst
updated: 2026-12-10
brief: ./brief.md
---
# Requirements: FEAT-006 Odds

### REQ-006-01: Store odds per team per market
Per (odds_date, market ∈ {game, p1}, team): spread line + price, moneyline, total line + price, start time text, fetched_at, source_url. Lines are numbers (`-1.5`, `5.5`), prices are integers (`+150` → 150).

### REQ-006-02: Parse the pasted/page block format
Parse blocks of: header row (time | SPREAD | MONEYLINE | TOTAL), team row, total row, team row, total row. The total for a team is the first value shaped like `5.5 (+112)` in the team's row or the row after it; the word `arrow` is ignored.
- Given `Odds.csv`, Then Calgary Flames: spread +1.5 (−170), ML 152, total 5.5 (+112); New Jersey Devils: −1.5 (+150), ML −171, total 5.5 (−128).
- Given `Odds_1P.csv`, Then Columbus Blue Jackets: +0.5 (−177), ML 122, total 1.5 (−120).

### REQ-006-03: Fetch from centsports
"Refresh Odds" fetches `https://www.centsports.com/nhl/picks/full-game` and `/first-period`, takes the date from the page, resolves names (source `centsports`), and stores a new snapshot per market.

### REQ-006-04: Odds for the Summary
For a game on a date return, per team: game ML; game total line (shown once per game); 1P ML; 1P spread (line + price as text, e.g. `-0.5 (+163)`); 1P total (e.g. `1.5 (-115)`), using the latest snapshot for that date and market, plus its fetched_at.
- Given full-game odds for 2025-03-20 and 1P odds only for 2025-03-11, Then 1P values for 2025-03-20 are empty (fixes D2) and the market is reported as missing.

### REQ-006-05: Staleness
Report each market's age; if older than a configurable limit (default 6 hours, `[NEEDS INPUT]` to confirm) the Summary marks it stale.

## Business rules
| ID | Rule | Source |
|---|---|---|
| BR-01 | Odds belong to a date; never show another date's odds | D2, D3 |

## Open questions
- [NEEDS INPUT] Staleness limit; keep every snapshot or only the latest (Q5).
- [NEEDS INPUT] Q6 scraping terms.
