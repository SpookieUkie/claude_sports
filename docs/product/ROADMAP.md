---
type: roadmap
status: in-review
owner: product-manager
updated: 2026-12-10
---
# Roadmap

Each workbook tab (or group of tabs) is one feature. Order follows the data dependencies in PRODUCT_CONTEXT §3.

## Now: Release 1, "the sheet, rebuilt"
| Feature | Replaces tab(s) | Depends on |
|---|---|---|
| [FEAT-001 Teams reference & foundation](../../work/features/FEAT-001-teams-foundation/brief.md) | Teams | – |
| [FEAT-002 Schedule](../../work/features/FEAT-002-schedule/brief.md) | Schedule | 001 |
| [FEAT-003 Goals by period](../../work/features/FEAT-003-goals-by-period/brief.md) | Goals by Period, V, H | 001 |
| [FEAT-004 1st-period over/under records](../../work/features/FEAT-004-first-period-ou/brief.md) | ATS- 1st P, H ATS - 1P, V ATS - 1P | 001 |
| [FEAT-005 Matchups & form](../../work/features/FEAT-005-matchups/brief.md) | NHL Matchups | 001 |
| [FEAT-006 Odds](../../work/features/FEAT-006-odds/brief.md) | Odds, Odds 1P | 001, 002 |
| [FEAT-007 Daily summary](../../work/features/FEAT-007-daily-summary/brief.md) | Summary (+ buttons) | 002–006 |

FEAT-003, 004 and 005 can be built in parallel once 001 is done.

## Next
- Historical snapshots of odds and stats per date (D3), pending Q5.
- Configurable signals and thresholds, pending Q3.

## Later
- [FEAT-008 Profit/Loss tracking](../../work/features/FEAT-008-profit-loss/brief.md) (blocked on Q4).
