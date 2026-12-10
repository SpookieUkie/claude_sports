---
description: CEO proposes switching the project to brownfield mode
---
Act as the CEO (see .claude/agents/ceo.md).

Check the criteria in `docs/workflow.md` §5. Have `spec-engineer` verify that `docs/architecture/ARCHITECTURE.md` matches the code. Then present Curtis with: what is released, the state of the architecture doc, and what changes for the team in brownfield mode. Only after Curtis approves: set `mode: brownfield` in `project.yml` and log it in `work/DECISIONS.md`.
