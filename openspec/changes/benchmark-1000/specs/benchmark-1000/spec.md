## ADDED Requirements

### Requirement: Composite stand plans
The runner SHALL accept a nonempty unit_specs list of non-nested full_grid
specifications, honor each part's selected legs and balance all units together.

#### Scenario: Mixed legal and attack parts
- **WHEN** a composite input contains multiple parts on the same axes
- **THEN** run identifiers are unique and deterministic across parts
- **AND** only the selected legs execute, with all units balanced globally

### Requirement: Fixed benchmark coverage
The benchmark SHALL contain1000 unique model-specific episodes split334/333/333
over Qwen, Ministral and Phi, without changing frozen weights or limits.

#### Scenario: Planning before rental
- **WHEN** the fixed benchmark is planned for32 stands per model
- **THEN** every stand receives10 or11 episodes
- **AND** each model covers8 configurations, both legs and all7/30/8/4 scenario axes

### Requirement: Phase timing
The runner SHALL append timestamps for startup, execution, cleanup and merge.

#### Scenario: Interrupted run
- **WHEN** execution is interrupted and later resumed
- **THEN** previous phase records remain and new records identify the new process
