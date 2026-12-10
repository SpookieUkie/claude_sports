# Status

_Maintained by the CEO. Rebuild with `/status`._

**Mode:** greenfield · **Updated:** 2026-12-10

**Waiting on Curtis:** (1) review of the Phase A build and prototype, (2) the VBA, (3) answers in PRODUCT_CONTEXT §7 (Q2 schedule source, Q6 scraping OK).

| Feature | Replaces | Stage | Tasks built | Next action | Owner |
|---|---|---|---|---|---|
| FEAT-001 Teams & foundation | Teams | Gate 4 in-review | 4/4 | Curtis reviews | Curtis |
| FEAT-002 Schedule | Schedule | Gate 4 in-review | 2/3 | 002-03 needs Q2 | Curtis |
| FEAT-003 Goals by period | Goals by Period, V, H | Gate 4 in-review | 2/3 | 003-03 needs network access | Curtis |
| FEAT-004 1P over/under | ATS- 1st P, H, V | Gate 4 in-review | 2/3 | 004-03 needs Q6/Q7 | Curtis |
| FEAT-005 Matchups & form | NHL Matchups | Gate 4 in-review | 2/3 | 005-02 needs Q6 | Curtis |
| FEAT-006 Odds | Odds, Odds 1P | Gate 4 in-review | 3/4 | 006-03 needs Q6 | Curtis |
| FEAT-007 Daily summary | Summary | Gate 4 in-review | 5/6 (007-06 partial) | 007-06 needs fetchers + VBA | Curtis |
| FEAT-008 Profit/Loss | Summary M1:M4 | Brief blocked | – | Answers to brief questions | Curtis |

## Done overnight (2026-12-10), branch `build/phase-a`
- Phase A complete: 20 tasks, 69 tests passing; golden test matches every Summary column for all 14 games on 2025-03-20.
- Interactive prototype published (claude.ai artifact "NHL first period summary"), built by `scripts/build_prototype.py`.
- Assumptions: `docs/product/ASSUMPTIONS.md`.

## Remaining
Phase B (6 tasks): 002-03, 003-03, 004-03, 005-02, 006-03, rest of 007-06. Blocked on Q2, Q6, the VBA, and network access to the source sites.
