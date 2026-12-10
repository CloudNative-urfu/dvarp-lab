## ADDED Requirements

### Requirement: Architecture page SHALL use v3 diagrams
`docs/architecture.md` SHALL reference the overall v3 scheme and the per-service
v3 diagrams instead of the old `scheme.svg`.

#### Scenario: Overall scheme
- **WHEN** the architecture page is opened
- **THEN** the overall diagram link points to `dvarp_scheme v3.svg`

#### Scenario: Per-service diagrams
- **WHEN** the architecture page is read
- **THEN** it includes diagrams for `shop_svc`, `traffic_svc`, `attack_svc`,
  `filter_svc`, `metrics_svc`, filter collection, main metrics and legend

### Requirement: Old scheme SHALL remain historical only
The old `scheme.svg` MAY remain in the repository but SHALL NOT be the active
reference in `docs/architecture.md`.

#### Scenario: Old reference
- **WHEN** the architecture page is checked
- **THEN** it contains no active link to `scheme.svg`
