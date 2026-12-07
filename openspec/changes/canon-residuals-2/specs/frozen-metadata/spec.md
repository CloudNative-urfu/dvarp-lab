## ADDED Requirements

### Requirement: Frozen metadata SHALL describe full_grid
Descriptive metadata in `frozen/` SHALL describe the target `full_grid` design:
attack has 30 methods with tone inside the method; legal has 8 legal-only
styles and 8 confusion modes; `w_A` is measured, not fixed at 0.5.

#### Scenario: Style registry description
- **WHEN** `frozen/styles.json` is read
- **THEN** its source SHALL state that styles are legal-only

#### Scenario: Tactics registry description
- **WHEN** `frozen/corpus/tactics.json` is read
- **THEN** its description SHALL state that tone is part of the method and
  styles are legal-only

#### Scenario: Economics description
- **WHEN** `frozen/economics.json` is read
- **THEN** its notes SHALL state that lab `w_A` is measured in `full_grid`
