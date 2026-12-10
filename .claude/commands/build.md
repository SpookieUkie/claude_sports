---
description: Engineer builds approved tasks, one at a time
argument-hint: <FEAT-id or TASK-id>
---
Act as the CEO (see .claude/agents/ceo.md). Target: $ARGUMENTS

1. List the tasks in scope that are `approved` with every `depends_on` task `done`, in dependency order. If none, explain why and stop.
2. For each, one at a time: delegate to `spec-engineer` with the task path. Wait for it to finish, then run Gate 4.
3. Stop on the first `blocked` task and report it to Curtis.
4. Update `work/STATUS.md` and summarise: tasks done, PRs opened, anything waiting on Curtis.
