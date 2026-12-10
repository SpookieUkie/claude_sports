# Status

_Maintained by the CEO. Rebuild with `/status`._

**Mode:** greenfield · **Updated:** 2026-12-10

**Waiting on Curtis:** review of the build (branch `build/phase-a`) and the local run; the VBA (.xlsm) is still useful for parity.

| Feature | Replaces | Stage | Tasks built | Next action | Owner |
|---|---|---|---|---|---|
| FEAT-001 Teams & foundation | Teams | Gate 4 in-review | 4/4 | Curtis reviews | Curtis |
| FEAT-002 Schedule | Schedule | Gate 4 in-review | 3/3 | Curtis reviews | Curtis |
| FEAT-003 Goals by period | Goals by Period, V, H | Gate 4 in-review | 3/3 | Curtis reviews | Curtis |
| FEAT-004 1P over/under | ATS- 1st P, H, V | Gate 4 in-review | 3/3 (computed, ADR-003) | Curtis reviews | Curtis |
| FEAT-005 Matchups & form | NHL Matchups | Gate 4 in-review | 3/3 | Curtis reviews | Curtis |
| FEAT-006 Odds | Odds, Odds 1P | Gate 4 in-review | 4/4 | Curtis reviews | Curtis |
| FEAT-007 Daily summary | Summary | Gate 4 in-review | 6/6 | Curtis reviews | Curtis |
| FEAT-008 Profit/Loss | Summary M1:M4 | Interim plays tracker built (A10) | – | Confirm or replace the rules | Curtis |
| FEAT-009 Interactive tabs | all other tabs | Built at Curtis's request 2026-12-10 | API + UI | Curtis reviews | Curtis |

## Done overnight (2026-12-10), branch `build/phase-a`
- Phase A complete: 20 tasks, 69 tests passing; golden test matches every Summary column for all 14 games on 2025-03-20.
- Interactive prototype published (claude.ai artifact "NHL first period summary"), built by `scripts/build_prototype.py`.
- Assumptions: `docs/product/ASSUMPTIONS.md`.

## Done 2026-12-10 (second request), branch `build/phase-a`
- Live fetchers: nhl.com schedule and goals by period (api), covers.com form, centsports.com game and 1P odds. 1P over/under computed from nhl.com game lines (ADR-003). Wired into Daily Update and Refresh Odds; CLI `nhl update`, `nhl odds refresh`, `nhl plays list`.
- Plays tracker fills Total Unit P/L.
- Every workbook tab as an interactive HTML tab (sort, filter, edit; edits saved).
- 91 tests passing.

## Remaining
- Curtis's review; VBA parity; Alembic; optional scheduled updates.
