## ADDED Requirements

### Requirement: Final campaign SHALL have a frozen pre-registration
The project SHALL publish a pre-registration document before the final campaign
that fixes the hypothesis, design, metrics, primary comparisons, statistical plan,
stop rules and deviation policy.

#### Scenario: Primary family
- **WHEN** the pre-registration is frozen
- **THEN** it names the 19 `role=main` configurations as the primary comparison
  family and treats baselines, controls and LOO as secondary

#### Scenario: No pilot
- **WHEN** resources do not allow a pilot
- **THEN** the document states that power is not calibrated and that deployment
  mini-tests are readiness checks only

#### Scenario: Post-freeze change
- **WHEN** a hypothesis, metric or primary comparison changes after the freeze
- **THEN** it is recorded as a deviation or a new pre-registration version
