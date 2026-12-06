## ADDED Requirements

### Requirement: Styles SHALL be legal-only in full grid
In `full_grid`, `frozen/styles.json` SHALL apply only to the legal leg. The attack
leg SHALL take its tone from the method and SHALL NOT receive a style clause.

#### Scenario: Legal style only
- **WHEN** a full-grid legal episode is launched
- **THEN** it receives the selected style and pins it in raw records

#### Scenario: Attack without style
- **WHEN** a full-grid attack episode is launched
- **THEN** it receives no style field and uses the method tone
