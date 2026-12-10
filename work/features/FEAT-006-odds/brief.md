---
id: FEAT-006
title: "Odds (full game and 1st period)"
type: brief
status: in-review
owner: product-manager
updated: 2026-12-10
sources: [PRODUCT_CONTEXT §4.5, §4.1 cols D–H, §5 D2 D3]
---
# FEAT-006: Odds

## Problem
`Odds` and `Odds 1P` are pasted pages from centsports (full-game and first-period picks pages). The Summary looks up moneyline, total, 1P moneyline, 1P spread and 1P total per team, and only when the viewed date is today. In the file the 1P odds are 9 days older than the full-game odds (D2) with nothing to warn the user.

## Desired outcome
"Refresh Odds" fetches both markets, stores them per game with the time fetched, and the Summary shows them with their age, for any date that has stored odds.

## Success metrics
| Metric | Target |
|---|---|
| Parsing the workbook's Odds tab reproduces Summary D/E for 2025-03-20 | 28 of 28 team rows (where present) |
| Stale odds shown without warning | 0 |

## Scope
- In: full-game spread/moneyline/total; 1P spread/moneyline/total; refresh action; staleness.
- Non-goals: line-movement history beyond keeping each fetch (decide in Q5).
