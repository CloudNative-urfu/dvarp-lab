## ADDED Requirements

### Requirement: SVG diagrams SHALL live under docs/diagrams
Current v3 diagrams SHALL live in `docs/diagrams/v3/` with kebab-case names; the old
scheme SHALL live in `docs/diagrams/legacy/`.

#### Scenario: Active diagram links
- **WHEN** `docs/architecture.md` is read
- **THEN** all diagram links point to `diagrams/v3/`

### Requirement: Human and agent docs SHALL be separated
The root `docs/` SHALL contain human-readable documents; `docs/kb/` SHALL contain
agent-first documents and an index.

#### Scenario: Agent docs
- **WHEN** `docs/kb/` is read
- **THEN** it contains `agent-manual.md`, `canon-drift-audit.md`, `lab-gap-review.md`
  and `README.md`

### Requirement: Active links SHALL be updated
README, AGENTS, openspec config, frozen/metrics README and moved docs SHALL point to
the new paths; historical OpenSpec changes SHALL NOT be rewritten.

#### Scenario: Old paths
- **WHEN** active docs are searched
- **THEN** there are no active links to `docs/scheme.svg` or `docs/agent-manual.md`

### Requirement: README SHALL cover launch troubleshooting
The README SHALL include concise instructions for ports, Python/NixOS, CLI/UI runs,
smoke, `--fresh`, `.env`, live/loopback and parallel campaigns.

#### Scenario: Troubleshooting
- **WHEN** the README launch section is read
- **THEN** it contains a troubleshooting block with concrete commands or fixes
