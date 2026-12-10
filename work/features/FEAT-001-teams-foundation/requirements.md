---
id: FEAT-001
type: requirements
status: in-review
owner: business-analyst
updated: 2026-12-10
brief: ./brief.md
---
# Requirements: FEAT-001 Teams reference & foundation

### REQ-001-01: Canonical teams
The system shall store the 32 current NHL teams with: id, full name, abbreviation, division (nullable).
- Given the seed runs, When I list teams, Then there are 32, including "Utah Hockey Club", "Vegas Golden Knights", "Seattle Kraken".

### REQ-001-02: Source aliases
The system shall store any number of aliases per team, each tagged with a source: `nhl_stats`, `schedule`, `covers`, `centsports`, `evanalytics`, `vegas_insider`, `oddsshark`.
- Given the Teams tab columns B, C, E, F, G, H, I, J, When seeded, Then each non-empty value is an alias of its row's team.

### REQ-001-03: Resolver
The system shall resolve (source, name) → team, comparing case-insensitively, trimmed, and with accents removed.
- Given "Montréal Canadiens" from nhl_stats, Then it resolves to the same team as "Montreal Canadiens" from schedule.
- Given "UTAH" from covers, Then it resolves to Utah Hockey Club (Teams!J holds "Utah").
- Given an unknown name, Then the resolver returns "unresolved" and records (source, name, first_seen) instead of failing silently.

### REQ-001-04: Unresolved report
The system shall list unresolved names so they can be added as aliases.
- Given unresolved names exist, When I run the report, Then each shows source, name and count.

### REQ-001-05: Configuration
The system shall read settings (database path, season id e.g. `20242025`, timezone `America/New_York`) from one config file or environment variables.

## Business rules
| ID | Rule | Source |
|---|---|---|
| BR-01 | One canonical team per franchise; Arizona Coyotes aliases map to Utah Hockey Club | Teams row 29 |

## Data
| Entity | Field | Type | Required |
|---|---|---|---|
| team | id, full_name, abbrev, division | int, text, text, text | id, full_name |
| team_alias | team_id, source, alias, normalized | int, text, text, text | all |
| unresolved_name | source, name, count, first_seen | text, text, int, timestamp | all |

## Non-functional
- Tests run with one command; CI runs them on every push.

## Open questions
- [NEEDS INPUT] Correct divisions for Vegas, Seattle, Utah (blank/outdated in Teams).
