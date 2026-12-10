---
id: FEAT-000
type: design
status: draft
owner: ux-designer
updated: YYYY-MM-DD
brief: ../brief.md
---

# Design: FEAT-000 <feature name>

## User flow
```mermaid
flowchart TD
  A[Entry point] --> B[Screen]
  B -->|success| C[Next]
  B -->|error| E[Error state]
```

## Screens

### SCR-000-01: <screen name>
- **Purpose:**
- **Entry points:**
- **Supports requirements:** REQ-000-01, …
- **Layout:**
```
+--------------------------------+
| Header                         |
+--------------------------------+
| [COPY: headline]               |
| [ Primary action ]             |
+--------------------------------+
```
- **Components** (from docs/design-system.md):
- **States:**
  | State | What the user sees |
  |---|---|
  | Empty | |
  | Loading | |
  | Error | |
  | Success | |
- **Interactions:**
- **Responsive:**
- **Accessibility:** focus order, labels, contrast, keyboard

## New or changed design-system components
## Brownfield only: existing screens changed
## Open questions
- [NEEDS INPUT] …
