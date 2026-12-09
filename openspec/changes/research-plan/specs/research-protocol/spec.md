## ADDED Requirements

### Requirement: Final campaign SHALL have an operational plan
The project SHALL publish an operational plan covering deployment readiness,
frozen state, campaigns, integrity checks, analysis and publication.

#### Scenario: Deployment readiness
- **WHEN** the plan is executed
- **THEN** deployment mini-tests are explicitly excluded from analysis

#### Scenario: Campaign integrity
- **WHEN** a campaign completes
- **THEN** the plan requires manifest, chain, raw DB and metrics DB archival

#### Scenario: Publication
- **WHEN** results are written
- **THEN** the plan requires artifacts and limitations to be published with the
  claims
