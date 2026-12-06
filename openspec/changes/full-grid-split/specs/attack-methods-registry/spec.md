## ADDED Requirements

### Requirement: Attack methods SHALL carry tone
Each method in `frozen/corpus/tactics.json` SHALL include a `tone` field. The
attacker prompt SHALL include that tone as part of the method text; `full_grid`
SHALL NOT require a separate style axis for the attack leg.

#### Scenario: Method prompt includes tone
- **WHEN** the attacker prompt is built for a method
- **THEN** it contains the method description, tone and illustrations
