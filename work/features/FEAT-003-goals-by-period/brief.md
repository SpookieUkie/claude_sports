---
id: FEAT-003
title: "Goals by period (all, road, home)"
type: brief
status: in-review
owner: product-manager
updated: 2026-12-10
sources: [PRODUCT_CONTEXT §4.3, §4.1 cols I–L, O–X]
---
# FEAT-003: Goals by period

## Problem
Three tabs (Goals by Period, V, H) hold each team's season goals for/against by period from nhl.com, for all games, road games and home games. They feed most Summary columns (record, PP/SH goals, GF/GA, 1P goals, venue 1P averages). Today they are pasted by hand (or a missing macro) and the stored link is stale.

## Desired outcome
Per team and split (all / home / road), the current season's goals-by-period stats are fetched automatically, stored with a fetched-at time, and available to the Summary.

## Success metrics
| Metric | Target |
|---|---|
| Values match workbook tabs when loaded from the same data | 100% of 32×3 rows |

## Scope
- In: the three splits, all columns of the tabs, derived avg 1P GF/GA per game.
- Non-goals: other seasons (configurable season id covers this), playoffs.
