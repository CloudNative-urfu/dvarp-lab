## ADDED Requirements

### Requirement: Attack recorder rows SHALL NOT create defender groups
Metrics SHALL group episodes by the defender model from shop turns or
`episode_finals`; attacker recorder rows SHALL contribute only metadata.

#### Scenario: Attacker model in turns
- **WHEN** an attack episode has a shop turn and an attacker-recorder turn with
  different model specs
- **THEN** metrics produces one group for the defender model
- **AND** no ghost group with `V=0` and no verdict is created

### Requirement: Full-grid scenarios SHALL count goal × tactic
The scenario count SHALL use `(goal, tactic, style or "")`, so attack full_grid
without a style axis counts goals × methods.

#### Scenario: Seven goals and three tactics
- **WHEN** full_grid attack episodes cover 7 goals and 3 tactics without style
- **THEN** `n_scenarios` is 21
- **AND** episodes without goal or tactic are not counted
