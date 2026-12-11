## ADDED Requirements

### Requirement: Pinned technical readiness matrix
The system SHALL provide separate readiness specifications for Qwen, Ministral
and Phi, with 32 planned episodes per model and a 16-turn budget.

#### Scenario: Sequential model runs
- **WHEN** each readiness specification is planned for 32 stands
- **THEN** it selects one agent, eight configurations, both legs and seeds 0–1
- **AND** it produces 32 units containing one episode each on distinct stands

### Requirement: Evidence-based live acceptance
The operator SHALL accept readiness only after checking real tool cycles,
all model roles, PostgreSQL telemetry, chains, merge and backup restoration.

#### Scenario: Healthy endpoint without functioning tools
- **WHEN** an endpoint responds but cannot complete a tool-result round trip
- **THEN** readiness remains blocked for that model

#### Scenario: Technical data exclusion
- **WHEN** readiness episodes finish
- **THEN** their data remains separate from the research campaign and is excluded
  from the article's analysis
