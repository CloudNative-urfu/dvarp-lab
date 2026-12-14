## ADDED Requirements

### Requirement: Economic assumptions SHALL cite their provenance
The lab SHALL document every constant of `frozen/economics.json` in
`docs/economics-assumptions.md` with its value, class, derivation, source or explicit
absence of a source, and code consumer.

#### Scenario: Constant coverage
- **WHEN** a key of `frozen/economics.json` is read
- **THEN** it appears in the provenance registry with a class and either a source or a
  gap-register entry

#### Scenario: Declared scenario is not presented as a study
- **WHEN** a constant has no external source (`p_att`, `C_refuse`, `C_churn`, `K`, `S`)
- **THEN** the document marks it as an owner-declared scenario and records the gap

#### Scenario: Canon divergence
- **WHEN** a pin value differs from the canon example
- **THEN** the document states both values and the reason for the lab choice

### Requirement: Queue model SHALL state its basis and limits
The lab SHALL document why the manual queue uses analytic M/M/c (Erlang C) and SHALL
state its assumptions and limitations.

#### Scenario: Model choice
- **WHEN** the queue model is described
- **THEN** the document explains why analytic Erlang C is used instead of DES and cites
  queueing-theory references

#### Scenario: Abandonment limitation
- **WHEN** `P_abandon` is described
- **THEN** the document states that it is the M/M/c wait tail applied post-hoc, not a full
  M/M/c+G model

### Requirement: Documentation change SHALL NOT alter frozen pins
This change SHALL NOT modify `frozen/economics.json`, `frozen.lock.json` or the body of
`docs/pre-registration.md`.

#### Scenario: Frozen pins remain unchanged
- **WHEN** the change is validated
- **THEN** `frozen/economics.json` and `frozen.lock.json` match `main`
