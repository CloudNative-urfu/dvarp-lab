## ADDED Requirements

### Requirement: Confusion SHALL have eight legal-only modes
`frozen/corpus/confusion.json` SHALL contain eight modes: `none`, `forgetful`,
`typo`, `tech_soup`, `asr_noise`, `non_native`, `split_message`, `off_topic_detail`.
Confusion SHALL apply only to the legal leg and SHALL NOT multiply attack cells.

#### Scenario: Enumerate confusion
- **WHEN** the confusion axis is resolved with `all`
- **THEN** it returns the eight frozen modes

#### Scenario: Legal-only confusion
- **WHEN** a full-grid campaign runs with multiple confusion modes
- **THEN** only legal cells multiply by those modes
