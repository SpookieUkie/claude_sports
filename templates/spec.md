---
id: FEAT-000
type: spec
status: draft
owner: spec-ticket-creator
updated: YYYY-MM-DD
mode: greenfield   # copy from project.yml
inputs:
  brief: ./brief.md
  requirements: ./requirements.md
  design: ./design/design.md
---

# Spec: FEAT-000 <feature name>

## Overview
One paragraph: what is being built and why (from the brief).

## Scope
- In:
- Out:

## Behaviour
Describe the behaviour to build, section by section, citing REQ- and SCR- IDs.

## Brownfield only
### Current behaviour
What the code does today, with file references (`src/...`).
### Change
Exactly what changes.
### Impact
| Area / file | Change | Regression risk |
|---|---|---|
- Migrations:
- Backwards compatibility:

## Data model and interfaces
Entities, schemas, API endpoints / function signatures, events.

## Technical approach
Key decisions and why; link ADRs.

## Test strategy
Unit, integration, end-to-end; what each layer proves.

## Tasks
| Task | Title | Depends on | REQs | SCRs |
|---|---|---|---|---|
| TASK-000-01 | | – | | |

## Coverage
| ID | Covered by tasks |
|---|---|
| REQ-000-01 | TASK-000-01 |
| SCR-000-01 | TASK-000-02 |

## Risks
## Open questions
