---
description: CEO advances a feature through its current gate
argument-hint: <FEAT-id>
---
Act as the CEO (see .claude/agents/ceo.md). Feature: $ARGUMENTS

Look at the feature folder and find its current stage:
- Brief `approved`, no requirements/design yet → delegate `business-analyst` and `ux-designer` **in parallel**, then run Gate 2.
- Requirements and design `approved`, no spec yet → delegate `spec-ticket-creator`, then run Gate 3.
- Any artifact `draft` or `changes-requested` → run its gate check.
- Tasks `in-review` after building → run Gate 4.

For each gate: write `reviews/<date>-gate-<n>.md` from `templates/review.md`. Send failures back to the owning agent (at most two rounds, then escalate to Curtis). On pass, set `status: in-review` and present a short summary plus questions to Curtis. Update `work/STATUS.md`.
