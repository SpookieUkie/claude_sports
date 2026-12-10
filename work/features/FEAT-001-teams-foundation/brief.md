---
id: FEAT-001
title: "Teams reference & project foundation"
type: brief
status: in-review
owner: product-manager
updated: 2026-12-10
sources: [PRODUCT_CONTEXT §4.6, §5 D1 D8]
---
# FEAT-001: Teams reference & project foundation

## Problem
Every source names teams differently: nhl.com "Montréal Canadiens", the schedule "Montreal Canadiens", covers "MON", centsports "Montreal Canadiens", evanalytics "Montreal Canadiens". The workbook maps them with a hand-kept Teams tab and per-formula lookups; one mismatch (D1) blanks Montreal on the Summary. Nothing else can be built until names resolve reliably.

## Target users
Curtis; and every other feature (internal dependency).

## Desired outcome
A project skeleton, and one team registry where any source's spelling resolves to one canonical team, with unknown names reported instead of silently blank.

## Success metrics
| Metric | Baseline | Target | How measured |
|---|---|---|---|
| Source team names resolving | Montreal fails on nhl.com | 100% of names in `source/csv/*` | Resolver test over all CSVs |

## Scope
- In: project scaffold, database, team registry with aliases per source, seed from the Teams tab, resolver, unknown-name report.
- Non-goals: divisions/standings features; Odds Shark / Vegas Insider aliases beyond storing them.

## Open questions
- Stack depends on Curtis's platform decision (ADR-001).
