# claude_sports: NHL first-period summary

Rebuilds the *NHL Goals by Period* Excel workbook as a Python web app, using a spec-driven AI agent team.

## Run it

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e .[dev]
nhl import-workbook          # load every tab from docs/product/source/csv
nhl serve                    # http://127.0.0.1:8000  (open ?date=2025-03-20 via the date picker)
pytest                       # 69 tests, including the golden check against the workbook
python scripts/build_prototype.py   # dist/prototype.html, runs without a server
```

Assumptions: `docs/product/ASSUMPTIONS.md`. Board: `work/STATUS.md`.

---

## The agent team

A spec-driven AI product team for Claude Code: a **CEO** agent overseeing a **Product Manager**, **Business Analyst**, **UX Designer**, **Spec Ticket Creator** and **Spec-Driven Engineer**, with you approving every stage before anything is built.

```
PRODUCT_CONTEXT.md → PM brief → BA requirements + UX design → Spec + tasks → Engineer builds
                      Gate 1          Gate 2 (together)          Gate 3          Gate 4
```

## Getting started

1. Open this repo in Claude Code (`claude` in the repo folder). The main session acts as the CEO; `CLAUDE.md` tells it how.
2. Paste your documentation into `docs/product/PRODUCT_CONTEXT.md` and remove the `[AWAITING DOCUMENTATION]` notice.
3. Run `/kickoff`. The team drafts the vision, roadmap, glossary and design system and asks you its open questions.
4. Run `/new-feature <name>` for the first roadmap item, then `/review FEAT-001` after each approval, and `/build FEAT-001` once tasks are approved.
5. Use `/approve` to accept an artifact and `/status` to see the board.

## Layout

| Path | Purpose |
|---|---|
| `CLAUDE.md` | Operating guide every session reads |
| `.claude/agents/` | The six role definitions |
| `.claude/commands/` | `/kickoff`, `/new-feature`, `/review`, `/approve`, `/build`, `/status`, `/go-brownfield` |
| `project.yml` | Mode (greenfield/brownfield), delegated gates, next IDs, stack |
| `docs/workflow.md` | Statuses, gate checklists, brownfield switch |
| `docs/product/` | Your documentation, vision, roadmap, glossary |
| `docs/design-system.md` | Shared UI tokens and components |
| `docs/architecture/` | Architecture doc and ADRs (the brownfield source of truth) |
| `templates/` | Brief, requirements, design, spec, task, review, ADR |
| `work/features/` | One folder per feature with all its artifacts and tasks |
| `work/STATUS.md`, `work/DECISIONS.md` | The CEO's board and decision log |
| `src/` | Product code (empty until the first tasks are built) |

## Greenfield → brownfield

The project starts in `mode: greenfield`. After the first release, `/go-brownfield` has the CEO propose switching; once you approve, every new feature is a delta spec against the existing code (*current behaviour → change → impact*). See `docs/workflow.md` §5.
