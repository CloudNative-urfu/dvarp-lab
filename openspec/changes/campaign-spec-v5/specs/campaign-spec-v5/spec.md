## ADDED Requirements

### Requirement: Current campaign spec SHALL be named campaign-v5.json
The machine-readable campaign spec SHALL live at `campaigns/campaign-v5.json`.

#### Scenario: Spec path
- **WHEN** the current campaign spec is resolved
- **THEN** it is read from `campaigns/campaign-v5.json`

#### Scenario: Volume unchanged
- **WHEN** `campaign-v5.json` is resolved
- **THEN** it yields 8 configs, 3 agent models, 2 attack seeds, 13 legal seeds and 20 064 episodes
