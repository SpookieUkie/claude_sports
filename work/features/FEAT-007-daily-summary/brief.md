---
id: FEAT-007
title: "Daily summary (dashboard, calculations, PLAY? signal)"
type: brief
status: in-review
owner: product-manager
updated: 2026-12-10
sources: [PRODUCT_CONTEXT §4.1, §6 BR-1..BR-7, §5]
---
# FEAT-007: Daily summary

## Problem
The Summary tab is the product: pick a date, see every game with odds, record, goals, first-period stats, streaks, projected totals and the PLAY? signal. It is ~1,000 lookup formulas over fixed ranges, driven by five buttons whose macros are missing, with known defects (D1–D5).

## Target users
Curtis.

## Desired outcome
A dashboard that, for any date, shows the same columns and the same numbers as the workbook (except where defects are fixed), with date navigation, Daily Update and Refresh Odds actions, and visible data freshness.

## Success metrics
| Metric | Target |
|---|---|
| Calculated values equal `summary_2025-03-20_expected.json` | All cells, 3 dp, except documented defect fixes (Montreal D1, 1P odds D2) |
| Steps to refresh everything | 1 click (Daily Update) |

## Scope
- In: calculation engine (all Summary formulas), PLAY? signal, date navigation (− / Today / +), dashboard table with the workbook's column groups and colour scales, Daily Update and Refresh Odds actions, freshness strip.
- Non-goals: Profit/Loss (FEAT-008), new signals.

## Open questions
- [NEEDS INPUT] Exact macro behaviour once the VBA arrives (Q1); actions are specified from button labels.
- [NEEDS INPUT] Threshold 58% configurable? (Q3)
