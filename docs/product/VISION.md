---
type: vision
status: in-review
owner: product-manager
updated: 2026-12-10
sources: [PRODUCT_CONTEXT.md §1–6]
---
# Vision

## Problem
The NHL Goals by Period workbook answers one daily question: *which of today's games are likely to have 2+ goals in the first period?* (PRODUCT_CONTEXT §1, BR-5). It does this by pasting data from four websites into twelve tabs and joining them with lookup formulas. That makes it slow to refresh, dependent on missing macros, and fragile: team-name mismatches blank out whole teams (D1), stale odds look current (D2), and fixed ranges drop data (D4).

## Users
Curtis (owner). Others: `[NEEDS INPUT]` (PRODUCT_CONTEXT §7 Q8).

## Value
One place that, for any date, shows every game with up-to-date odds, scoring-by-period stats, form, 1P over/under history, the projected 1P and game totals, and the PLAY? signal, refreshed reliably from its sources with clear freshness.

## Principles
1. **Same answers first.** Version 1 reproduces the workbook's calculations exactly (fixture: `source/summary_2025-03-20_expected.json`), then fixes its defects.
2. **One component per tab.** Each source tab becomes an independent, testable ingest component; the Summary becomes a calculation engine plus a dashboard.
3. **Freshness is visible.** Every number shows when it was fetched and from where.
4. **Team names are solved once,** in one alias table, never per-formula.

## Non-goals (v1)
- Placing bets or connecting to sportsbooks.
- New models or signals beyond those in the workbook (until Curtis asks).
- Profit/Loss tracking (placeholder only; FEAT-008 waits on input).

## Open questions
See PRODUCT_CONTEXT §7.
