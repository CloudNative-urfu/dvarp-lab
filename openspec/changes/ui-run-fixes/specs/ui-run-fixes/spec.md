## ADDED Requirements

### Requirement: Episode IDs SHALL distinguish configurations
The launcher SHALL include the configuration in attack and legal episode IDs without
changing scenario seed derivation.

#### Scenario: Same scenario, two configs
- **WHEN** two cells share the same run, scenario, seed and index but differ in config
- **THEN** their attack and legal episode IDs are different

#### Scenario: UI dialog
- **WHEN** a pair is opened for a multi-config run
- **THEN** it contains only that configuration's channel messages

### Requirement: Episode outbox SHALL be concurrency-safe
The shop SHALL serialise finalisation, delivery and enqueue per episode so concurrent
reset/restore drains cannot pop an empty outbox.

#### Scenario: Two concurrent drains
- **WHEN** two callers flush the same episode outbox
- **THEN** no IndexError occurs and no record is delivered twice

### Requirement: Config lock SHALL be line-ending independent
The config lock check SHALL normalise CRLF to LF before hashing.

#### Scenario: Windows checkout
- **WHEN** a frozen config is checked out with CRLF bytes
- **THEN** its SHA-256 still matches `configs.lock.json`

### Requirement: Remote customer model SHALL be a verification pin
The campaign customer check SHALL allow a non-frozen model on a non-local endpoint and
SHALL keep the frozen model requirement on loopback.

#### Scenario: Remote endpoint
- **WHEN** `LAB_CUSTOMER_LLM_BASE_URL` is non-local and the model is outside the frozen set
- **THEN** the campaign is allowed and marked remote

#### Scenario: Local endpoint
- **WHEN** the customer endpoint is loopback and the model differs from frozen
- **THEN** the campaign is refused

### Requirement: Live customer and attacker SHALL disable reasoning
The traffic and attack live clients SHALL send `reasoning.enabled=false`.

#### Scenario: Request body
- **WHEN** a live customer or attacker call is made
- **THEN** its chat-completions body contains `reasoning: {enabled: false}`

### Requirement: UI remote runs SHALL compute remote metrics
The UI SHALL pass the remote-metrics checkbox into the run compute step.

#### Scenario: Remote run with compute
- **WHEN** a remote run finishes with compute enabled
- **THEN** Results contains its metrics without a manual recompute

### Requirement: UI volume SHALL distinguish pairs and dialogues
The UI SHALL report paired volume as pairs and actual dialogues, and progress SHALL use
`units_done`/`units_total`.

#### Scenario: Paired volume
- **WHEN** a paired run has 17 episodes per cell and 2 configs
- **THEN** the UI reports 34 pairs / 68 dialogues, not 34 episodes
