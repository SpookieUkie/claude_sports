---
description: Record Curtis's approval of an artifact
argument-hint: <path to artifact or FEAT-id + gate> [notes]
---
Curtis approves: $ARGUMENTS

1. Set `status: approved` and `updated:` to today on the named artifact(s). For Gate 3 this includes `spec.md` and every task file in the feature.
2. Fill in *Curtis's decision* in the latest matching review in `reviews/`.
3. Log the approval in `work/DECISIONS.md`.
4. Update `work/STATUS.md` and say what happens next.

Only run this when Curtis has asked for it in this session.
