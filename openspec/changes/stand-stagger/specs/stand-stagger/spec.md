## ADDED Requirements

### Requirement: Positive stagger SHALL delay stand starts
The runner SHALL delay the first unit of stand `i` by `i * stagger_seconds` when
`--stagger-seconds` is positive.

#### Scenario: Four staggered stands
- **WHEN** four stands run with `--stagger-seconds 20`
- **THEN** stands start their first units after 0, 20, 40 and 60 seconds
- **AND** the delay is interruptible by the runner stop event

### Requirement: Zero stagger SHALL preserve behavior
The runner SHALL not wait when `--stagger-seconds` is zero.

#### Scenario: Default run
- **WHEN** the flag is omitted
- **THEN** no staggering delay is applied
- **AND** the existing plan and unit behavior is unchanged

### Requirement: Stagger SHALL be pinned in the plan
The runner SHALL record `stagger_seconds` in `plan.json` and `stand.json`, and
SHALL include it in the plan signature.

#### Scenario: Repeated plan with different stagger
- **WHEN** an existing campaign directory is loaded with another `stagger_seconds`
- **THEN** the runner refuses the plan and requires a new `--dir`
