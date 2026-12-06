## ADDED Requirements

### Requirement: Campaign SHALL support paired and full-grid modes
Launcher SHALL accept `mode=paired|full_grid`. In `full_grid`, attack cells SHALL
be `configs × goals × tactics × agent_models × attacker_models × seeds × episodes`
and legal cells SHALL be `configs × styles × confusion × agent_models × seeds ×
legal_episodes`. Attack SHALL NOT include `styles` or `confusion`.

#### Scenario: Full grid volume
- **WHEN** a campaign uses `full_grid`
- **THEN** volume SHALL be the sum of attack and legal episodes, not paired cells

#### Scenario: No attack duplication by confusion
- **WHEN** confusion has multiple modes
- **THEN** attack episode count SHALL remain independent of confusion count
