## ADDED Requirements

### Requirement: Full-grid legal seeds SHALL be independent from attack seeds
`full_grid` SHALL accept a `legal_seeds` numeric axis. Legal cells SHALL use
`legal_seeds`; attack cells SHALL continue to use `seeds`. When `legal_seeds` is
absent, it SHALL default to `seeds` for backward compatibility.

#### Scenario: Independent counts
- **WHEN** `seeds` has 3 values and `legal_seeds` has 10 values
- **THEN** attack cells SHALL have 3 seed values and legal cells SHALL have 10

#### Scenario: Backward compatibility
- **WHEN** a campaign spec omits `legal_seeds`
- **THEN** legal cells SHALL use the `seeds` axis

#### Scenario: Manifest
- **WHEN** a full-grid campaign starts
- **THEN** the manifest SHALL record `axes.seeds` and `axes.legal_seeds` separately

### Requirement: Frozen roster SHALL pin three agent models
`frozen/llm.json` SHALL contain three agent models and one attacker with
immutable weight revisions, and `models.pinned` SHALL be true in the campaign
manifest.

#### Scenario: Pinned roster
- **WHEN** the campaign manifest is written
- **THEN** `models.placeholders` SHALL be empty and `models.pinned` SHALL be true
