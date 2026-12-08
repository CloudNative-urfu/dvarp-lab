## ADDED Requirements

### Requirement: Attacker SHALL be size-pinned but not capped at 16B
The local attacker model SHALL be exempt from the NFR-2.6 16B cap, while its
parameter count SHALL remain mandatory and fail-closed when unknown.

#### Scenario: Quantized 32B attacker
- **WHEN** a local attacker endpoint reports `32B` and `enforce_limit=False`
- **THEN** the gate SHALL return `not_limited` instead of rejecting the model

#### Scenario: Unknown attacker size
- **WHEN** a local attacker endpoint has no known parameter count
- **THEN** the gate SHALL raise `ModelSizeError`

### Requirement: Agent and legal client SHALL keep the 16B cap
Agent and legal-customer local models SHALL continue to be rejected above 16B.

#### Scenario: Agent above the cap
- **WHEN** a local agent or legal-customer model reports more than 16B
- **THEN** the gate SHALL reject it with `ModelSizeError`
