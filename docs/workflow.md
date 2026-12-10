# Workflow, Statuses and Gates

## 1. Feature folder

Every feature lives in its own folder:

```
work/features/FEAT-001-<slug>/
├── brief.md            # Product Manager
├── requirements.md     # Business Analyst
├── design/
│   ├── design.md       # UX Designer
│   └── *.html|*.png    # optional wireframes / exports
├── spec.md             # Spec Ticket Creator
├── tasks/
│   ├── TASK-001-01.md  # Spec Ticket Creator writes, Engineer builds
│   └── TASK-001-02.md
└── reviews/
    └── <date>-gate-<n>.md   # CEO gate checks and Curtis's decisions
```

Feature IDs are sequential: `FEAT-001`, `FEAT-002`, … Task IDs are `TASK-<feat number>-<nn>`.

Loose ideas, feedback and bug reports that are not features yet go in `work/inbox/`. The PM triages them into the roadmap.

## 2. Statuses

Every artifact has a `status` in its front matter:

| Status | Meaning | Set by |
|---|---|---|
| `draft` | Being written, or sent back with changes | Owning agent |
| `in-review` | Passed the CEO's gate check, waiting on Curtis | CEO |
| `approved` | Curtis accepted it; downstream work may start | Curtis (or `/approve`) |
| `changes-requested` | Curtis or the CEO wants changes; see `reviews/` | CEO / Curtis |
| `in-progress` | Task being built | Engineer |
| `blocked` | Cannot proceed; reason in *Open questions* | Any agent |
| `done` | Task merged / feature released | CEO after merge |

Any approved artifact that is later edited goes back to `draft` and through its gate again.

## 3. Gates

The CEO runs each checklist and writes the result to `reviews/<date>-gate-<n>.md` from `templates/review.md`. A failed item sends the artifact back to its owner. A passing artifact is set to `in-review` and presented to Curtis.

### Gate 1: Brief
- [ ] Problem, users, outcome and success metrics stated
- [ ] Every product fact traces to `PRODUCT_CONTEXT.md`, an approved artifact or `DECISIONS.md`
- [ ] Scope and non-goals explicit
- [ ] Small enough for roughly 3–10 tasks
- [ ] Brownfield: names the existing capability it changes

### Gate 2: Requirements + Design (reviewed together)
- [ ] Every requirement has an ID, is testable and maps to a brief goal
- [ ] Acceptance criteria in Given / When / Then
- [ ] Every screen has an ID, a flow, and all states (empty, loading, error, success)
- [ ] Requirements and design agree: each SCR lists its REQs; no REQ needing UI lacks a screen
- [ ] No unresolved `[NEEDS INPUT]` that blocks the spec
- [ ] Brownfield: current behaviour and must-not-change behaviour captured

### Gate 3: Spec + Tasks
- [ ] Spec covers every REQ and SCR (coverage table complete)
- [ ] No behaviour added that is not in requirements or design
- [ ] Each task is small, ordered, has acceptance criteria and named tests
- [ ] Dependencies form a valid order (no cycles)
- [ ] Brownfield: *Current behaviour*, *Change* and *Impact* filled with real file references and regression risks

### Gate 4: Task done
- [ ] Acceptance criteria met; named tests exist and pass; full suite green
- [ ] Only the files in the spec's *Impact* touched (or deviation explained)
- [ ] Implementation notes filled; architecture docs/ADRs updated if structure changed
- [ ] Commits reference the TASK ID

When all tasks in a feature are `done`, the CEO marks the feature `done` and updates `ROADMAP.md` and `STATUS.md`.

## 4. Delegating gates

By default Curtis approves every gate. He can let the CEO approve some gates in `project.yml`:

```yaml
gates:
  delegated_to_ceo: [4]   # e.g. CEO may approve finished tasks; Curtis still approves 1–3
```

## 5. Greenfield → Brownfield

**Greenfield** starts with `mode: greenfield`. Early features build the foundation; the engineer records stack and structure decisions as ADRs.

The CEO proposes the switch (`/go-brownfield`) when:
- the first release (the first roadmap milestone) is `done`, and
- `docs/architecture/ARCHITECTURE.md` accurately describes the codebase.

Once Curtis approves, the CEO sets `mode: brownfield` and logs it in `DECISIONS.md`. From then on:
- Briefs name the capability they change.
- Requirements capture current and must-not-change behaviour.
- Specs are **delta specs**: *Current behaviour → Change → Impact*, with real file references.
- The engineer follows existing conventions and touches only the listed files.
- Each finished feature updates `ARCHITECTURE.md` so the next spec starts from the truth.
