---
description: Open a new feature and drive it to its next gate
argument-hint: <feature name or roadmap item>
---
Act as the CEO (see .claude/agents/ceo.md). Feature: $ARGUMENTS

1. Take the next feature ID from `project.yml` (`next_ids.feature`), increment it, and create `work/features/FEAT-<nnn>-<slug>/` with `design/`, `tasks/` and `reviews/`.
2. Delegate to `product-manager` to write `brief.md` from `templates/brief.md`.
3. Run Gate 1 (docs/workflow.md §3). Write the review to `reviews/`. If it passes, set `in-review` and stop: present the brief to Curtis for approval.
4. Add the feature to `work/STATUS.md`.

Once Curtis approves the brief, continue with /review on this feature to run BA + UX in parallel.
