## ADDED Requirements

### Requirement: Full-grid campaign SHALL support stand units
In `full_grid`, the spec SHALL accept `legs` (subset of attack/legal), a fixed
`run_id`, a `stand_id` written to the manifest, and `resume`. With `resume`, an
episode with a filter final SHALL be skipped and an episode with turns but no final
SHALL be rerun under a new id `-rK` with the same seed. `paired` SHALL reject these keys.

#### Scenario: Resume after interruption
- **WHEN** a unit reruns with one finished and one interrupted episode
- **THEN** only the interrupted one runs, as `<id>-r2`
