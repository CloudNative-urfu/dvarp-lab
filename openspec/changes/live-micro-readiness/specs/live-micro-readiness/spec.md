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

### Requirement: Guard completion cassette delivery
The shop SHALL deliver successful guard model request-response pairs through
the episode's shared raw.llm_calls sink, including the guard model pin.

#### Scenario: Live Guardian allows a turn
- **WHEN** Guardian returns No during a shop turn
- **THEN** filter receives a role=guard cassette entry with its request and response
- **AND** the external turn response retains only text, ended and session_status

### Requirement: Customer cassette model identity
Customer cassette entries SHALL identify the actual configured customer model,
independently of the agent model used to group the enclosing raw record.

#### Scenario: Phi agent with Qwen customer
- **WHEN** Qwen generates a legal customer reply in a Phi episode
- **THEN** the cassette model pin identifies Qwen as legal_customer
- **AND** the enclosing record retains the Phi agent model_spec
