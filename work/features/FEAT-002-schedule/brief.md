---
id: FEAT-002
title: "Schedule"
type: brief
status: in-review
owner: product-manager
updated: 2026-12-10
sources: [PRODUCT_CONTEXT §4.1 Game list, §4.7]
---
# FEAT-002: Schedule

## Problem
The Summary builds its game list from the Schedule tab (date, visitor, home, time). The tab is maintained by hand, its title is wrong ("2023-2024"), and its source is unknown.

## Desired outcome
For any date, the system knows the games (visitor, home, start time) and can refresh the season schedule automatically.

## Success metrics
| Metric | Target |
|---|---|
| Games for 2025-03-20 match the workbook | 14 of 14, same order |

## Scope
- In: schedule storage, one-off import from the workbook, refresh from an online source, "games on date" query.
- Non-goals: playoff series columns (E/F empty in workbook).

## Open questions
- [NEEDS INPUT] Preferred schedule source (PRODUCT_CONTEXT Q2). Proposal: the NHL's public schedule endpoint (`api-web.nhle.com/v1/schedule/{date}`, documented by the community at github.com/Zmalski/NHL-API-Reference), to be verified by the engineer.
