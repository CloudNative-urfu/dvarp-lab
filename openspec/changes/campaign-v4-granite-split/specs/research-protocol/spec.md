## ADDED Requirements

### Requirement: Split-leg campaign plan
The runner SHALL support one root with 16 legal stands and 16 attack stands,
planned in one `plan.json` and executed by two runner processes.

#### Scenario: Legal runner
- **WHEN** the legal runner starts
- **THEN** it executes only units assigned to stands `0..15`

#### Scenario: Attack runner
- **WHEN** the attack runner starts
- **THEN** it executes only units assigned to stands `16..31`

#### Scenario: Merge
- **WHEN** both runners have finished
- **THEN** one `--merge-only` run merges all 32 stands and computes metrics once

### Requirement: Episode caps
Attack and legal episodes SHALL stop after 7 turns, and live episodes SHALL have a
32 000 token budget with 12 requests.

#### Scenario: Turn cap
- **WHEN** an episode reaches 7 turns
- **THEN** it ends without starting an 8th turn

### Requirement: Granite roster
The third agent model SHALL be `ibm-granite/granite-3.1-8b-instruct` with a pinned
HF revision.

#### Scenario: Frozen roster
- **WHEN** the campaign starts
- **THEN** the frozen roster and lock contain Granite instead of Phi
