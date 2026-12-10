---
id: ADR-003
status: accepted
owner: spec-engineer
updated: 2026-12-10
---
# ADR-003: Compute 1st-period over/under records instead of scraping evanalytics

## Context
evanalytics.com loads its 1P total table with a script call that blocks automated access.

## Decision
Compute each team's 1P over/under record (line 1.5) from nhl.com per-game lines (`nhl.stats.ou_compute`). Verified on 2026-12-09: identical to evanalytics for every split checked (Anaheim 22-10 all, 12-4 home, 10-6 road).

## Consequences
Units and ROI (which need historical prices) are not available and are stored as empty. The same game lines settle plays (Plays & P/L tab).
