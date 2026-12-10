---
id: FEAT-004
title: "1st-period over/under records"
type: brief
status: in-review
owner: product-manager
updated: 2026-12-10
sources: [PRODUCT_CONTEXT §4.4, §4.1 cols Y–AC, BR-1, BR-2]
---
# FEAT-004: 1st-period over/under records

## Problem
`ATS- 1st P` (all games), `H ATS - 1P` (home) and `V ATS - 1P` (road) hold each team's 1st-period over/under record and betting results from evanalytics. The all-games tab drives the core signal: % games 1P over → % chance 1P over → PLAY?. The H/V tabs are collected but never used.

## Desired outcome
The three record sets refresh automatically and the all-games set feeds the Summary exactly as today.

## Success metrics
| Metric | Target |
|---|---|
| Over/Under counts match the workbook when loaded from it | 32×3 rows |

## Scope
- In: all three splits stored; all-games used by the Summary.
- Non-goals: using H/V splits in the signal until Curtis decides (Q7).
