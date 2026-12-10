---
id: FEAT-005
title: "Matchups & team form (covers.com)"
type: brief
status: in-review
owner: product-manager
updated: 2026-12-10
sources: [PRODUCT_CONTEXT §4.2, §4.1 cols M, N, AE, AF]
---
# FEAT-005: Matchups & team form

## Problem
The NHL Matchups tab is an Excel web query of covers.com's printsheet: per team playing that day, season / home-away / last-5 records, goals for/against per game, PP%/PK% and current streaks. The Summary uses GF/GA per game and the SU and O/U streaks. The query is tied to Excel and uses covers' own abbreviations.

## Desired outcome
Each day's team form is fetched from covers, stored per date, and available to the Summary.

## Success metrics
| Metric | Target |
|---|---|
| Parsed values for 2025-03-20 equal the workbook tab | 28 of 28 teams |

## Scope
- In: all printsheet columns, stored per date.
- Non-goals: other covers pages.

## Open questions
- [NEEDS INPUT] Scraping terms (Q6).
- Raw HTML of the printsheet is not in the workbook; the engineer must capture a sample page as a test fixture.
